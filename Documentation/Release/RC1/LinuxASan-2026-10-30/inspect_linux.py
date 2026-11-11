from pathlib import Path
import subprocess,json,hashlib,re
r=Path('/src/.qualification/Codespace-ASan');root=r/'lanes/linux-x64-asan/scratch/out/Products'; runners=list(root.rglob('JSONVaporTests-test-runner'));assert len(runners)==1
runner=runners[0];directory=runner.parent;shared=directory/'JSONVaporTests.so';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def run(args):
 p=subprocess.run(args,capture_output=True,text=True,timeout=60);assert p.returncode==0,(args,p.stderr);return p.stdout
symbols=run(['nm','-D',str(runner)]);assert re.search(r'\b[Tt]\s+__asan_init\b',symbols)
objects=[]
for name in ['JSONVapor','JSON','JSONSchema','Vapor']:
 p=directory/(name+'.o');text=run(['nm','-u',str(p)]);markers=sorted(set(re.findall(r'__asan_[A-Za-z0-9_]+',text)));assert markers,(name,str(p));objects.append({'name':name,'path':str(p),'sha256':sha(p),'asan_symbols':markers})
log=(r/'linux-x64-asan-runtime-proof.log').read_text(errors='replace');assert 'AddressSanitizer Init done' in log and 'LeakSanitizer: checking for leaks' in log and re.search(r'Test run with 28 tests in 6 suites passed',log);assert 'ERROR: AddressSanitizer' not in log and 'ERROR: LeakSanitizer' not in log
result={'status':'passed-scoped','scope':'ELF runner includes __asan_init; actual test run initialized ASan and checked for leaks; four shipping/dependency objects reference ASan; empty XCTest runner failure separate','runner':{'path':str(runner),'sha256':sha(runner),'elf_header':run(['readelf','-h',str(runner)]),'ldd':run(['ldd',str(runner)])},'test_module':{'path':str(shared),'sha256':sha(shared)},'objects':objects,'runtime_initialization_lines':[x for x in log.splitlines() if 'AddressSanitizer Init done' in x or 'LeakSanitizer: checking for leaks' in x], 'tests':28};(r/'asan-artifact.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':result['status'],'objects':len(objects),'tests':28,'runner_sha256':result['runner']['sha256']}))
