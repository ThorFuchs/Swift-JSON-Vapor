#!/usr/bin/env python3
"""Verify all surviving V1 package checkouts after executed commands; no resolution or writes upstream."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).absolute().parents[1];OUT=ROOT/'.qualification/V1'
def main():
    target=OUT/'FINAL_GRAPHS';target.mkdir();rows=[]
    for lane,package,count in [('mac-debug',ROOT,31),('mac-release',ROOT,31),('mac-demo',ROOT/'Examples/VaporServer',31),('mac-asan',ROOT,31),('mac-tsan',ROOT,31),('collections-control',ROOT/'Reproducers/TSanCollections',1),('collections-thread',ROOT/'Reproducers/TSanCollections',1)]:
        argv=[sys.executable,str(ROOT/'Scripts/verify_graph.py'),'--scratch-path',str(OUT/'lanes'/lane/'scratch'),'--package',str(package),'--output',str(target/(lane+'.json'))]
        p=subprocess.run(argv,capture_output=True,text=True);(target/(lane+'.log')).write_text(p.stdout+p.stderr)
        assert p.returncode==0,p.stderr
        graph=json.loads((target/(lane+'.json')).read_text());assert graph['checkout_count']==count
        rows.append({'lane':lane,'checkout_count':count,'lock_sha256':graph['lock_sha256'],'argv':argv,'exit_status':p.returncode,'evidence':str(target/(lane+'.json'))})
    (target/'RESULT.json').write_text(json.dumps({'status':'passed','graphs':rows,'scope':'Fresh final source-control graph verification; not a new compilation, test or Linux execution.'},indent=2)+'\n')
    print(json.dumps({'status':'passed','graphs':len(rows),'checkout_comparisons':sum(row['checkout_count'] for row in rows)},indent=2))
if __name__=='__main__':main()
