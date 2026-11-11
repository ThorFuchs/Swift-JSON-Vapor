#!/usr/bin/env python3
"""Prepared native CI recipe. --plan-only is configuration evidence, never execution."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).absolute().parents[1]
LOCK='034b92905444af435174213bad3d62813bd5fd656e687c7402779465938c865c'

def preserve_consumer(consumer, out):
    """Keep independent inputs and any actual lock, including after a failed lane."""
    if consumer.is_dir():
        shutil.copytree(consumer,out/'NativePublicConsumer',ignore=shutil.ignore_patterns('.build','.swiftpm'))

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--profile',type=Path,required=True)
    ap.add_argument('--evidence-dir',type=Path,required=True);ap.add_argument('--plan-only',action='store_true')
    args=ap.parse_args();out=args.evidence_dir.absolute();out.mkdir(parents=True,exist_ok=True)
    profile=args.profile.absolute();kind=json.loads(profile.read_text())['platform'];plan=[]
    def run(argv):
        plan.append([str(s) for s in argv])
        if not args.plan_only:subprocess.run(plan[-1],cwd=ROOT,check=True)
    host=out/'ci-host.json'
    host_data={'system':platform.system(),'machine':platform.machine(),
               'github':{key:os.environ.get(key) for key in ['GITHUB_SHA','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SERVER_URL','GITHUB_REPOSITORY','GITHUB_JOB','RUNNER_ARCH','RUNNER_ENVIRONMENT']},
               'image_index':os.environ.get('QUALIFICATION_IMAGE_INDEX'),'image_child':os.environ.get('QUALIFICATION_IMAGE_CHILD'),
               'scope':'CI context; native status additionally requires hosted-runner architecture and actual tool/test receipts',
               'plan_only':args.plan_only}
    host.write_text(json.dumps(host_data,indent=2)+'\n')
    def qualify(label,lane,package,command,configuration='debug',cwd=None):
        argv=[sys.executable,str(ROOT/'Scripts/qualify.py'),'--wave','V1','--profile',str(profile),'--label',label,
              '--evidence-dir',str(out),'--host-evidence',str(host),'--lane',lane,'--package',str(package),
              '--configuration',configuration,'--timeout','1800','--min-free-bytes','4500000000',
              '--disk-floor-bytes','2500000000']
        if cwd:argv+=['--cwd',str(cwd)]
        run(argv+['--',*command])
        if not args.plan_only and hashlib.sha256((ROOT/'Package.resolved').read_bytes()).hexdigest()!=LOCK:
            raise ValueError('Root lock changed during CI qualification')
    for config in ['debug','release']:
        lane=kind+'-'+config
        qualify('ci-'+config,lane,ROOT,['swift','test','-c',config,'-j','4','--force-resolved-versions'],config)
        qualify('ci-'+config+'-graph',lane,ROOT,[sys.executable,str(ROOT/'Scripts/verify_graph.py'),
            '--scratch-path',str(out/'lanes'/lane/'scratch'),'--package',str(ROOT),'--output',str(out/('graph-'+config+'.json'))],config)
    # A genuinely separate public package; normal resolve generates its own lock.
    with tempfile.TemporaryDirectory(prefix='jsonvapor-ci-consumer-') as temporary:
        consumer=Path(temporary)/'PublicConsumer'
        if not args.plan_only:
            shutil.copytree(ROOT/'Examples/PublicConsumer',consumer)
            manifest=consumer/'Package.swift';manifest.write_text(manifest.read_text().replace('.package(path:"../..")','.package(path:"'+str(ROOT)+'")'))
        try:
            qualify('ci-consumer-resolve','consumer',consumer,['swift','package','resolve'])
            qualify('ci-consumer-build','consumer',consumer,['swift','build','-c','debug','-j','4','--force-resolved-versions'])
            qualify('ci-consumer-bin-path','consumer',consumer,['swift','build','-c','debug','--show-bin-path','--force-resolved-versions'])
            discovery=out/'consumer-binary.json'
            run([sys.executable,str(ROOT/'Scripts/discover_executable.py'),'--query-receipt',str(out/'ci-consumer-bin-path.json'),
                 '--build-receipt',str(out/'ci-consumer-build.json'),'--product','PublicConsumer','--output',str(discovery)])
            binary='<discovered PublicConsumer>' if args.plan_only else json.loads(discovery.read_text())['binary']
            qualify('ci-consumer-run','consumer',consumer,[binary],cwd=consumer)
            qualify('ci-consumer-graph','consumer',consumer,[sys.executable,str(ROOT/'Scripts/verify_graph.py'),
                '--scratch-path',str(out/'lanes/consumer/scratch'),'--package',str(consumer),'--output',str(out/'graph-consumer.json')])
        finally:
            if not args.plan_only:preserve_consumer(consumer,out)
    example=ROOT/'Examples/VaporServer'
    qualify('ci-demo-build','demo',example,['swift','build','-c','debug','-j','4','--force-resolved-versions'])
    qualify('ci-demo-bin-path','demo',example,['swift','build','-c','debug','--show-bin-path','--force-resolved-versions'])
    discovery=out/'demo-binary.json'
    run([sys.executable,str(ROOT/'Scripts/discover_executable.py'),'--query-receipt',str(out/'ci-demo-bin-path.json'),
         '--build-receipt',str(out/'ci-demo-build.json'),'--product','VaporJSONExample','--output',str(discovery)])
    binary='<discovered VaporJSONExample>' if args.plan_only else json.loads(discovery.read_text())['binary']
    qualify('ci-demo-http','demo',example,[sys.executable,str(ROOT/'Scripts/http_witness.py'),'--binary',binary,
        '--output',str(out/'HTTP'),'--source-root',str(ROOT),'--discovery-receipt',str(discovery)])
    qualify('ci-demo-graph','demo',example,[sys.executable,str(ROOT/'Scripts/verify_graph.py'),
        '--scratch-path',str(out/'lanes/demo/scratch'),'--package',str(example),'--output',str(out/'graph-demo.json')])
    report={'status':'plan-only' if args.plan_only else 'passed','native_execution':not args.plan_only,'commands':plan}
    (out/'CI_RECIPE.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'commands':len(plan),'native_execution':report['native_execution']},indent=2))

if __name__=='__main__':main()
