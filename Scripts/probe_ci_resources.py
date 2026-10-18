#!/usr/bin/env python3
"""Read-only primary-source CI provenance; registry metadata only, no layer pulls."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import sys
import urllib.error
import urllib.request

def digest(data): return hashlib.sha256(data).hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--image-digest',required=True);args=ap.parse_args()
    out=args.output.absolute();out.mkdir(parents=True,exist_ok=True)
    records=[];verified={};started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    def fetch(name,url,headers=None,persist=True):
        request=urllib.request.Request(url,headers={'User-Agent':'JSONVapor-V1-read-only-provenance',**(headers or {})})
        try:
            with urllib.request.urlopen(request,timeout=40) as response:
                data=response.read(5000000);status=response.status;returned=dict(response.headers)
        except urllib.error.HTTPError as error:
            data=error.read(100000);status=error.code;returned={}
        except (OSError,urllib.error.URLError) as error:
            records.append({'name':name,'url':url,'unavailable':str(error)});return None
        if persist:
            (out/name).write_bytes(data)
            records.append({'name':name,'url':url,'status':status,'sha256':digest(data),'bytes':len(data),
                            'docker_content_digest':returned.get('Docker-Content-Digest')})
        else:
            records.append({'name':name,'url':url,'status':status,'body':'Ephemeral anonymous pull token omitted'})
        return data if status==200 else None
    for repository,revision in [('checkout','d23441a48e516b6c34aea4fa41551a30e30af803'),
                                ('upload-artifact','b7c566a772e6b6bfb58ed0dc250532a479d7789f')]:
        data=fetch(repository+'-commit.json','https://api.github.com/repos/actions/'+repository+'/git/commits/'+revision)
        action=fetch(repository+'-action.yml','https://raw.githubusercontent.com/actions/'+repository+'/'+revision+'/action.yml')
        verified[repository]={'requested_revision':revision,'commit_sha_matches':bool(data and json.loads(data).get('sha')==revision),
                              'action_definition_fetched':bool(action),'executed':False}
    docs=fetch('hosted-runners.html','https://docs.github.com/en/actions/reference/runners/github-hosted-runners')
    verified['runner_labels']={label:bool(docs and label.encode() in docs) for label in ['ubuntu-24.04','ubuntu-24.04-arm','xcode-27']}
    fetch('swift-official-install.html','https://www.swift.org/install/linux/ubuntu/24_04/')
    token_data=fetch('registry-anonymous-authorization','https://auth.docker.io/token?service=registry.docker.io&scope=repository:library/swift:pull',persist=False)
    if token_data:
        token=json.loads(token_data)['token']
        headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json'}
        image=fetch('swift-pinned-index.json','https://registry-1.docker.io/v2/library/swift/manifests/'+args.image_digest,headers)
        tag=fetch('swift-6.4.0-noble-index.json','https://registry-1.docker.io/v2/library/swift/manifests/6.4.0-noble',headers)
        valid=bool(image and 'sha256:'+digest(image)==args.image_digest)
        verified['image']={'requested_digest':args.image_digest,'index_hash_matches':valid,
                           'official_6_4_0_noble_tag_same_index':bool(image and tag and image==tag),'children':[],
                           'layers_downloaded':False,'tool_executed':False}
        if valid:
            for descriptor in json.loads(image).get('manifests',[]):
                target=descriptor.get('platform',{})
                if target.get('os')!='linux' or target.get('architecture') not in ['amd64','arm64']:continue
                arch=target['architecture'];child=fetch('swift-'+arch+'-manifest.json','https://registry-1.docker.io/v2/library/swift/manifests/'+descriptor['digest'],headers)
                assert child and 'sha256:'+digest(child)==descriptor['digest']
                config_digest=json.loads(child)['config']['digest']
                config=fetch('swift-'+arch+'-config.json','https://registry-1.docker.io/v2/library/swift/blobs/'+config_digest,headers)
                assert config and 'sha256:'+digest(config)==config_digest
                metadata=json.loads(config)
                verified['image']['children'].append({'platform':target,'digest':descriptor['digest'],'config_digest':config_digest,
                    'config_architecture':metadata.get('architecture'),'config_os':metadata.get('os'),
                    'distribution_environment':metadata.get('config',{}).get('Env',[]),'config_hash_verified':True})
    else: verified['image']={'requested_digest':args.image_digest,'unavailable':'Registry metadata authorization unavailable','tool_executed':False}
    report={'started_utc':started,'ended_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'argv':[sys.executable,*sys.argv],'cwd':str(Path.cwd()),'script_sha256':digest(Path(__file__).read_bytes()),
            'verified':verified,'requests':records,'remote_write_actions':[],
            'scope':'Resource metadata verification only; no container/CI/native Linux execution; unqualified recipes remain disabled'}
    (out/'PROVENANCE.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(verified,indent=2))

if __name__=='__main__':main()
