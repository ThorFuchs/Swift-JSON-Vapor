import hashlib,json,os,platform,subprocess,tarfile
from pathlib import Path
home=Path.home(); incoming=home/"''"; archive=incoming/'Swift-JSON-Vapor-Codespace-Source-2026-10-30.tar.gz'; prep=json.loads((incoming/'PREPARATION.json').read_text()); source=json.loads((incoming/'SOURCE_HASHES.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(archive)==prep['archive_sha256']=='cf623ac51f8e76b6650d36a5d23aee0d7275a6842f2c7a4fce04f27babab24d2';assert sha(incoming/'SOURCE_HASHES.json')==prep['source_map_sha256'];assert platform.system()=='Linux' and platform.machine()=='x86_64'
root=Path('/workspaces/jsonvapor-asan-candidate');root.mkdir(exist_ok=False)
with tarfile.open(archive,'r:gz') as t:
 for m in t.getmembers():
  p=Path(m.name);assert not p.is_absolute() and '..' not in p.parts and (m.isdir() or m.isfile())
 t.extractall(root)
pkg=root/'Swift-JSON-Vapor';actual={p.relative_to(pkg).as_posix():sha(p) for p in pkg.rglob('*') if p.is_file()};assert actual==source;assert actual['Package.resolved']=='9f502d37661b9baeec99123e3804cd0a5683ecd71dd550a58008379d2db285cd'
def capture(cmd):
 r=subprocess.run(cmd,capture_output=True,text=True,timeout=30);return {'argv':cmd,'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr}
host={'scope':'Provider-backed x86_64 host observation; guest and provider identities require review; no tests yet','codespace':os.environ.get('CODESPACE_NAME'),'provider':'GitHub Codespaces','machine_type':'basicLinux32gb','archive_sha256':sha(archive),'source_map_sha256':sha(incoming/'SOURCE_HASHES.json'),'uname':capture(['uname','-a']),'lscpu':capture(['lscpu']),'os_release':Path('/etc/os-release').read_text(),'dmi_product':Path('/sys/class/dmi/id/product_name').read_text().strip(),'dmi_vendor':Path('/sys/class/dmi/id/sys_vendor').read_text().strip(),'storage':capture(['df','-B1','/workspaces']),'docker_image':capture(['docker','image','inspect','swift@sha256:31d14d727f4451f25e29bac9c42563a098c39ac66415e8bad970f48038e38aca','--format','{{json .}}'])}
e=pkg/'.qualification/Codespace-ASan';e.mkdir(parents=True);(e/'host.json').write_text(json.dumps(host,indent=2)+'\n');print('verified snapshot',len(actual),'files; package',pkg);print('disk',host['storage']['stdout'])
