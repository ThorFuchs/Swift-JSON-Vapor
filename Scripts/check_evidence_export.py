#!/usr/bin/env python3
"""Exercise CI failure-evidence export with genuine failed receipts and bounded exclusion sentinels."""
import argparse,hashlib,json,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).absolute().parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();args.output.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix='v1-export-check-') as temporary:
        base=Path(temporary);source=base/'input';source.mkdir();target=base/'ci-evidence'
        for name in ['linux-tsan.json','linux-tsan.log']:
            shutil.copy2(ROOT/'Documentation/Release/RC1/LinuxNative-2026-10-30/evidence'/name,source/name)
        bootstrap=source/'CI-BOOTSTRAP';bootstrap.mkdir()
        (bootstrap/'packages.sha256.txt').write_text('synthetic hash receipt\n')
        hidden=['lanes/security','cache','scratch','modules','python','configuration','.git','.build','.swiftpm','DIAGNOSTIC_DEPENDENCIES','packet','PRESERVED']
        for name in hidden:
            path=source/name/'sentinel.json';path.parent.mkdir(parents=True);path.write_text('SYNTHETIC-EXCLUDE-SENTINEL')
        (source/'linked.json').symlink_to(source/'linux-tsan.json')
        argv=[sys.executable,str(ROOT/'Scripts/export_evidence.py'),'--evidence-dir',str(source),'--output',str(target)]
        p=subprocess.run(argv,capture_output=True,text=True);(args.output/'export-command.log').write_text(p.stdout+p.stderr);assert p.returncode==0
        manifest=json.loads((target/'EXPORT.json').read_text());files=manifest['files']
        assert set(files)=={'linux-tsan.json','linux-tsan.log','CI-BOOTSTRAP/packages.sha256.txt','Locks/Package.resolved','Locks/Examples/VaporServer/Package.resolved'}
        for name,digest in files.items():assert sha(target/name)==digest
        assert sha(target/'linux-tsan.log')==json.loads((target/'linux-tsan.json').read_text())['output_sha256']
        shutil.copy2(target/'EXPORT.json',args.output/'EXPORT.json')
        result={'status':'passed','argv':argv,'exit_status':p.returncode,'exported_files':files,'excluded_directories':hidden,'symlink_excluded':True,'scope':'Local export logic including genuine failed command output and genuine locks. Synthetic exclusion markers are tooling fixtures, not credentials. No remote upload or CI/native Linux execution.'}
        (args.output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
