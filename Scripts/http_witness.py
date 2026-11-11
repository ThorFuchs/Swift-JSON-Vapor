#!/usr/bin/env python3
"""Real localhost TCP witnesses for the independently built demo; no SwiftPM/fetch."""
import argparse, concurrent.futures, datetime, hashlib, http.client, json, os, platform
from pathlib import Path
import signal, socket, subprocess, tempfile, threading, time
from http_json_oracle import exact, equivalent

SENTINELS=[b'BODY-SENTINEL',b'HEADER-SENTINEL',b'SCHEMA-SENTINEL',b'USERINFO-SENTINEL']

def sha(data): return hashlib.sha256(data).hexdigest()

def demo_environment(inherited, port):
    # Vapor's configuration reader consumes generic address environment keys.
    # Containers commonly supply HOSTNAME, which otherwise overrides loopback.
    env = inherited.copy()
    for key in ('PORT', 'BIND', 'UNIX_SOCKET'):
        env.pop(key, None)
    env['HOSTNAME'] = '127.0.0.1'
    env['JSONVAPOR_PORT'] = str(port)
    return env

def main():
    global ROOT, OUT, BINARY
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--binary',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--source-root',type=Path,required=True)
    ap.add_argument('--discovery-receipt',type=Path,required=True)
    args=ap.parse_args()
    if not all(p.is_absolute() for p in [args.binary,args.output,args.source_root,args.discovery_receipt]):
        ap.error('Supply explicit absolute paths')
    ROOT=args.source_root; OUT=args.output; BINARY=args.binary
    if not BINARY.is_file() or not os.access(BINARY,os.X_OK): ap.error('Discovered binary is not executable')
    discovery=json.loads(args.discovery_receipt.read_text())
    if discovery['status']!='passed' or discovery['binary']!=str(BINARY) or discovery['binary_sha256']!=sha(BINARY.read_bytes()):
        ap.error('Binary does not match its actual build/bin-path discovery receipt')
    OUT.mkdir(parents=True,exist_ok=True)
    records=[]; guard=threading.Lock(); journal=OUT/('http-'+str(os.getpid())+'.jsonl')
    probe=socket.socket(); probe.bind(('127.0.0.1',0)); port=probe.getsockname()[1]; probe.close()
    def request(label,method,path,body=None,expected=200,chunked=False,context=None):
        headers={'Content-Type':'application/json','Authorization':'Bearer HEADER-SENTINEL','User-Agent':'HEADER-SENTINEL'}
        if context is not None: headers['X-Context']=context
        connection=http.client.HTTPConnection('127.0.0.1',port,timeout=15)
        try:
            payload=(body[i:i+4096] for i in range(0,len(body),4096)) if chunked else body
            connection.request(method,path,body=payload,headers=headers,encode_chunked=chunked)
            response=connection.getresponse(); data=response.read(); pairs=response.getheaders()
            status=response.status
        finally: connection.close()
        lengths=[v for k,v in pairs if k.lower()=='content-length']
        transfers=[v for k,v in pairs if k.lower()=='transfer-encoding']
        assert len(set(lengths))<=1,label+' conflicting lengths'
        if lengths: assert int(lengths[0])==len(data) and not transfers,label+' invalid framing'
        safe=not any(s in data for s in SENTINELS) if status>=400 else True
        record={'case':label,'method':method,'path':path,'status':status,'headers':pairs,'response_bytes':len(data),
                'response_sha256':sha(data),'request_sha256':sha(body) if body is not None else None,
                'chunked_request':chunked,'framing_verified':True,'safe_public_error':safe}
        with guard:
            records.append(record)
            with journal.open('a') as stream: stream.write(json.dumps(record)+'\n')
        cancellation_abort = path in ['/cancel-before','/cancel-work'] and status==500
        if cancellation_abort:
            # Pinned NIOHTTPServer.abortRequest sends this exact HTTP/1.1 fallback
            # when the already-cancelled handler cannot write its host response.
            assert data==b'' and lengths==['0'],label+' cancellation fallback body'
            assert any(k.lower()=='connection' and v.lower()=='close' for k,v in pairs),label+' cancellation did not close'
        else:
            assert status==expected,label+' wrong status'
        assert safe,label+' public confidentiality failure'
        if status>=400 and not cancellation_abort:
            assert len(data)<128,label+' unbounded public error'
            category={
                '/echo':'syntax' if status==400 else 'transport-budget',
                '/validated':'schema-invalid', '/input-budget':'input-budget',
                '/schema-operation':'schema-operation', '/schema-resource':'json-operation',
                '/output-budget':'json-operation', '/config-failure':'json-operation',
                '/model-failure':'model-operation', '/context-failure':'model-operation',
                '/cancel-before':'cancelled', '/cancel-work':'cancelled'
            }[path]
            assert equivalent(exact(data),{'error':category}),label+' incorrect failure category'
        if path!='/health' and not cancellation_abort:
            assert any(k.lower()=='content-type' and v.startswith('application/json') for k,v in pairs),label+' media type'
        assert not any(k.lower()=='authorization' for k,v in pairs),label+' secret response header'
        return data
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    with tempfile.TemporaryDirectory(prefix='jsonvapor-demo-cwd-') as cwd:
        env=demo_environment(os.environ, port)
        log_path=OUT/('http-server-'+str(os.getpid())+'.log')
        with log_path.open('wb') as log:
            process=subprocess.Popen([str(BINARY)],cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                for _ in range(300):
                    if process.poll() is not None: raise AssertionError('Demo exited before admission')
                    try:
                        c=http.client.HTTPConnection('127.0.0.1',port,timeout=0.2); c.request('GET','/health'); r=c.getresponse(); ready=r.status==200 and r.read()==b'ok'; c.close()
                        if ready: break
                    except (OSError,http.client.HTTPException): pass
                    time.sleep(0.1)
                else: raise AssertionError('Demo startup timeout')
                assert request('health','GET','/health')==b'ok'
                doc=exact(request('exact','GET','/exact'))
                assert equivalent(doc, exact(b'{"large":9007199254740993,"precise":0.1,"exponent":1e400,"zero":0}'))
                raw='{"large":9007199254740993,"fraction":0.1,"exp":1e400,"zero":-0,"é":1,"e\\u0301":2,"astral":"🧪","present":null}'.encode()
                echoed=exact(request('exact-unicode-echo','POST','/echo',raw)); assert equivalent(echoed,exact(raw)) and len(echoed)==8
                valid=b'{"name":"accepted","price":0.1}'
                assert equivalent(exact(request('validated','POST','/validated',valid)),exact(valid))
                for label,raw in [('malformed',b'{"secret":"BODY-SENTINEL"} trailing'),('duplicate',b'{"a":1,"\\u0061":2}'),('bad-utf8',b'"\xff"'),('surrogate',b'"\\uD800"'),('second-document',b'{} {}'),('nonfinite',b'NaN')]:
                    request(label,'POST','/echo',raw,400)
                request('schema-invalid','POST','/validated',b'{"name":"BODY-SENTINEL","price":-1}',422)
                request('parser-input-budget','POST','/input-budget',b'{"secret":"BODY-SENTINEL"}',413)
                overlimit=b'"'+b'x'*20000+b'"'
                request('transport-known-length','POST','/echo',overlimit,413)
                request('transport-chunked','POST','/echo',overlimit,413,True)
                request('schema-operational','POST','/schema-operation',b'null',500)
                request('schema-evaluation-resource','POST','/schema-resource',b'"'+b'x'*4097+b'"',500)
                for path in ['output-budget','model-failure','config-failure','context-failure']: request(path,'GET','/'+path,expected=500)
                assert equivalent(exact(request('default-context','GET','/context')),'default')
                barrier=threading.Barrier(17)
                def success(i):
                    raw=('{"large":'+str(9007199254740993+i)+',"owner":"request-'+str(i)+'"}').encode()
                    barrier.wait()
                    assert equivalent(exact(request('concurrent-success-'+str(i),'POST','/echo',raw)),exact(raw))
                    assert equivalent(exact(request('concurrent-context-'+str(i),'GET','/context',context='ctx-'+str(i))),'ctx-'+str(i))
                def failure():
                    barrier.wait(); request('concurrent-independent-failure','POST','/validated',b'{"name":"BODY-SENTINEL","price":-1}',422)
                with concurrent.futures.ThreadPoolExecutor(max_workers=17) as pool:
                    futures=[pool.submit(success,i) for i in range(16)]+[pool.submit(failure)]
                    for future in futures: future.result()
                for path in ['cancel-before','cancel-work']:
                    try: request(path,'GET','/'+path,expected=503)
                    except (http.client.RemoteDisconnected,ConnectionResetError) as error:
                        records.append({'case':path,'status':'connection-closed','terminal':True,'error_type':type(error).__name__})
                    assert request('healthy-after-'+path,'GET','/health')==b'ok'
                # Real transport failure: the declared body is incomplete at a TCP half-close.
                with socket.create_connection(('127.0.0.1',port),timeout=5) as transport:
                    transport.sendall(b'POST /echo HTTP/1.1\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: 1000\r\nConnection: close\r\n\r\n{"secret":"BODY-SENTINEL')
                    transport.shutdown(socket.SHUT_WR); data=b''
                    while True:
                        piece=transport.recv(65536)
                        if not piece: break
                        data+=piece
                    assert not data or data.startswith(b'HTTP/1.1 500'), 'Truncated transport misclassified or published success'
                    assert not any(s in data for s in SENTINELS), 'Truncated transport disclosed input'
                    records.append({'case':'truncated-transport','response_sha256':sha(data),'response_bytes':len(data),'terminal':True,'status_line':data.split(b'\r\n',1)[0].decode(errors='replace')})
                assert request('healthy-after-transport','GET','/health')==b'ok'
            finally:
                if process.poll() is None:
                    os.killpg(process.pid,signal.SIGTERM)
                    try: process.wait(timeout=10)
                    except subprocess.TimeoutExpired: os.killpg(process.pid,signal.SIGKILL); process.wait()
                log.flush()
        logs=log_path.read_bytes()
        assert not any(s in logs for s in SENTINELS),'Captured server logs disclosed sentinel'
        assert b'Cancellation checkpoint' in logs and b'512' in logs,'Missing owned-work checkpoint'
        assert logs.count(b'category=cancelled ') == 2,'Missing distinct cancellation classifications'
        assert logs.count(b'category=transport ') == 1,'Collection failure lost transport classification'
        report={'status':'passed','started_utc':started,'ended_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
                'server_argv':[str(BINARY)],'server_cwd':cwd,'outside_repository':not Path(cwd).is_relative_to(ROOT),
                'source_root':str(ROOT),'host_system':platform.system(),'host_machine':platform.machine(),
                'discovery_receipt':str(args.discovery_receipt),'discovery_sha256':sha(args.discovery_receipt.read_bytes()),
                'instrumentation':discovery['lane_context']['instrumentation'],
                'runtime_environment':{k:env.get(k) for k in ['ASAN_OPTIONS','TSAN_OPTIONS','DYLD_PRINT_LIBRARIES','LD_DEBUG']},
                'binary_sha256':sha(BINARY.read_bytes()),'port':port,'server_exit_status':process.returncode,
                'oracle_sources':{p.name:sha(p.read_bytes()) for p in [Path(__file__),Path(__file__).with_name('http_json_oracle.py')]},
                'server_log':log_path.name,'journal':journal.name,'server_log_sha256':sha(logs),'server_logs_confidential':True,
                'transport_failure_category_verified':True,'cancellation_categories_verified':2,
                'owned_encoding_elements_before_cancellation':512,'concurrent_successes':16,'concurrent_context_checks':16,'independent_failure':True,
                'negative_zero_policy':'mathematical zero; source spelling/sign not promised','receipts':records}
        encoded=json.dumps(report,indent=2)+'\n'
        (OUT/('HTTP_RECEIPTS-'+str(os.getpid())+'.json')).write_text(encoded)
        (OUT/'HTTP_RECEIPTS.json').write_text(encoded)
        print(json.dumps({'status':'passed','http_receipts':len(records),'concurrent_successes':16,'independent_failure':True,'outside_repository':True},indent=2))

if __name__=='__main__': main()
