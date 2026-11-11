#!/usr/bin/env python3
"""Temporary TLS credentials; real NIO SSL handshake and recovery witnesses."""
import argparse,hashlib,http.client,json,os,signal,socket,ssl,subprocess,tempfile,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--binary',type=Path,required=True);p.add_argument('--discovery',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
d=json.loads(a.discovery.read_text());digest=hashlib.sha256(a.binary.read_bytes()).hexdigest();assert d['status']=='passed' and d['binary']==str(a.binary) and d['binary_sha256']==digest
cases=[];failure=None;exitcode=None;startup_errors=[];s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
with tempfile.TemporaryDirectory(prefix='stack-tls-') as temp:
 t=Path(temp);config=t/'openssl.cnf';cert=t/'cert.pem';key=t/'key.pem';config.write_text('[req]\ndistinguished_name=dn\nx509_extensions=ext\nprompt=no\n[dn]\nCN=localhost\n[ext]\nsubjectAltName=DNS:localhost,IP:127.0.0.1\nbasicConstraints=critical,CA:TRUE\nkeyUsage=critical,digitalSignature,keyEncipherment,keyCertSign\n')
 cmd=['openssl','req','-x509','-newkey','rsa:2048','-nodes','-keyout',str(key),'-out',str(cert),'-days','1','-config',str(config)]
 generated=subprocess.run(cmd,capture_output=True,text=True,timeout=30);assert generated.returncode==0,generated.stderr
 (a.output/'certificate.pem').write_bytes(cert.read_bytes());env=os.environ.copy();env.update(JSONVAPOR_PORT=str(port),STACK_TLS_CERT=str(cert),STACK_TLS_KEY=str(key));trusted=ssl.create_default_context(cafile=str(cert));trusted.set_alpn_protocols(['http/1.1'])
 with (a.output/'server.log').open('wb') as log:
  server=subprocess.Popen([str(a.binary)],cwd=t,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  def get(path):
   c=http.client.HTTPSConnection('localhost',port,context=trusted,timeout=8)
   try:
    c.request('GET',path);r=c.getresponse();body=r.read();return r.status,body,r.getheaders()
   finally:c.close()
  try:
   for _ in range(100):
    if server.poll() is not None:raise AssertionError('TLS server exited during startup')
    try:
     status,body,headers=get('/health')
     if status==200 and body==b'ok':break
    except (OSError,ssl.SSLError,http.client.HTTPException) as e:
     if repr(e) not in startup_errors: startup_errors.append(repr(e))
    time.sleep(.1)
   else:raise AssertionError('TLS startup timeout')
   cases.append({'case':'trusted-handshake-health','status':status,'passed':True})
   status,body,headers=get('/html/%3CAda%3E');assert status==200 and body==b'<p>Hello &lt;Ada&gt;!</p>';cases.append({'case':'trusted-rendered-html','status':status,'passed':True})
   untrusted=ssl.create_default_context()
   try:
    with socket.create_connection(('127.0.0.1',port),timeout=8) as raw:
     with untrusted.wrap_socket(raw,server_hostname='localhost'):pass
    raise AssertionError('untrusted certificate unexpectedly accepted')
   except ssl.SSLError as e:cases.append({'case':'untrusted-certificate-rejected','error_type':type(e).__name__,'passed':True})
   try:
    with socket.create_connection(('127.0.0.1',port),timeout=8) as raw:
     with trusted.wrap_socket(raw,server_hostname='wrong.example'):pass
    raise AssertionError('wrong hostname unexpectedly accepted')
   except ssl.SSLError as e:cases.append({'case':'wrong-hostname-rejected','error_type':type(e).__name__,'passed':True})
   raw=socket.create_connection(('127.0.0.1',port),timeout=8);secure=trusted.wrap_socket(raw,server_hostname='localhost');secure.sendall(b'GET /exact HTTP/1.1\r\nHost: localhost\r\n\r\n');secure.close();cases.append({'case':'client-close-after-request','passed':True,'scope':'connection closed immediately; no claim that specific buffered-write fault was reached'})
   status,body,headers=get('/health');assert status==200 and body==b'ok';cases.append({'case':'healthy-recovery','status':status,'passed':True})
  except BaseException as e:failure=repr(e)
  finally:
   os.killpg(server.pid,signal.SIGTERM)
   try:exitcode=server.wait(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(server.pid,signal.SIGKILL);exitcode=server.wait(timeout=5);failure=failure or 'server did not stop'
result={'status':'passed' if not failure and len(cases)==6 else 'failed','binary_sha256':digest,'certificate_sha256':hashlib.sha256((a.output/'certificate.pem').read_bytes()).hexdigest(),'certificate_generation_argv':cmd,'python_ssl':ssl.OPENSSL_VERSION,'cases':cases,'failure':failure,'startup_errors':startup_errors,'server_exit':exitcode,'scope':'macOS localhost HTTP/1.1 TLS only; temporary self-signed credential. Does not establish production PKI, mTLS, exhaustive closed-channel handling, Linux or sanitizer qualification.'}
(a.output/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':result['status'],'cases':len(cases),'failure':failure},indent=2));raise SystemExit(0 if result['status']=='passed' else 1)
