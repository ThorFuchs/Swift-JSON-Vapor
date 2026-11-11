#!/usr/bin/env python3
"""Exercise the shared host over localhost TCP, with server-side overlap proof."""
import argparse, concurrent.futures, hashlib, http.client, json, os, signal, socket, subprocess, tempfile, time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--binary',type=Path,required=True);p.add_argument('--discovery',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=False);discovery=json.loads(a.discovery.read_text());digest=hashlib.sha256(a.binary.read_bytes()).hexdigest()
assert discovery['status']=='passed' and discovery['binary']==str(a.binary) and discovery['binary_sha256']==digest
s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close();records=[];failure=None;exitcode=None

def request(case,method,path,body=None):
 c=http.client.HTTPConnection('127.0.0.1',port,timeout=30)
 try:
  c.request(method,path,body=body,headers={'Content-Type':'application/json','Authorization':'Bearer HEADER-SENTINEL','User-Agent':'HEADER-SENTINEL'})
  r=c.getresponse();data=r.read();headers=r.getheaders();return {'case':case,'status':r.status,'headers':headers,'body':data}
 finally:c.close()

def record(r):
 data=r.pop('body');r.update(response_bytes=len(data),response_sha256=hashlib.sha256(data).hexdigest());records.append(r);return data

with tempfile.TemporaryDirectory(prefix='stack-host-') as cwd, (a.output/'server.log').open('wb') as log:
 env=os.environ.copy();env['JSONVAPOR_PORT']=str(port);process=subprocess.Popen([str(a.binary)],cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
 try:
  for _ in range(300):
   if process.poll() is not None:raise AssertionError('host exited during startup')
   try:
    r=request('startup','GET','/health');data=record(r)
    if r['status']==200 and data==b'ok':break
   except (OSError,http.client.HTTPException):pass
   time.sleep(.1)
  else:raise AssertionError('startup timeout')
  r=request('html-escaped','GET','/html/%3CAda%3E');data=record(r);assert r['status']==200 and data==b'<p>Hello &lt;Ada&gt;!</p>' and any(k.lower()=='content-type' and v.startswith('text/html') for k,v in r['headers'])
  r=request('typed-codable','POST','/typed',b'{"name":"Ada","count":7}');data=record(r);assert r['status']==200 and json.loads(data)=={'name':'Ada','count':7}
  jobs=[]
  with concurrent.futures.ThreadPoolExecutor(max_workers=17) as pool:
   for i in range(8):jobs.append((f'json-{i}',pool.submit(request,f'json-{i}','POST','/overlap/json',('{"n":'+str(9007199254740993+i)+',"owner":"json-'+str(i)+'"}').encode())))
   for i in range(8):jobs.append((f'html-{i}',pool.submit(request,f'html-{i}','GET',f'/overlap/html/user{i}')))
   jobs.append(('independent-invalid',pool.submit(request,'independent-invalid','POST','/overlap/failure',b'{"count":"BODY-SENTINEL"}')))
   for name,future in jobs:
    r=future.result();data=record(r)
    assert b'HEADER-SENTINEL' not in data and b'BODY-SENTINEL' not in data
    assert not any(k.lower()=='authorization' for k,v in r['headers'])
    if name.startswith('json-'):
     i=int(name.split('-')[1]);assert r['status']==200 and json.loads(data)=={'n':9007199254740993+i,'owner':name}
    elif name.startswith('html-'):
     i=int(name.split('-')[1]);assert r['status']==200 and data==f'<p>Hello user{i}!</p>'.encode()
    else:assert r['status']==422 and json.loads(data)=={'error':'schema-invalid'}
  r=request('server-overlap-arrivals','GET','/overlap/arrivals');data=record(r);assert r['status']==200 and data==b'17'
  r=request('recovery','GET','/health');data=record(r);assert r['status']==200 and data==b'ok'
 except BaseException as e:
  failure=repr(e)
 finally:
  os.killpg(process.pid,signal.SIGTERM)
  try:exitcode=process.wait(timeout=10)
  except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);exitcode=process.wait(timeout=5);failure=failure or 'host did not terminate after SIGTERM'
logbytes=(a.output/'server.log').read_bytes();safe=not any(x in logbytes for x in (b'HEADER-SENTINEL',b'BODY-SENTINEL',b'SCHEMA-SENTINEL'))
result={'status':'passed' if not failure and safe else 'failed','binary_sha256':digest,'port':port,'records':records,'failure':failure,'server_exit':exitcode,'server_log_confidential':safe,'scope':'Local HTTP/1.1 shared JSONVapor+LiquidVapor host. Barrier establishes 17 simultaneous admitted handlers; Content imported only; no TLS or Content exposure.'}
(a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':result['status'],'cases':len(records),'failure':failure,'server_log_confidential':safe,'server_exit':exitcode},indent=2));raise SystemExit(0 if result['status']=='passed' else 1)
