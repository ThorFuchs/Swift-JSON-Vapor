#!/usr/bin/env python3
"""Verify retained native evidence and bind final compilation inputs to its receipts."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).absolute().parents[1]
OUT = ROOT / '.qualification/V0_5'

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path): return json.loads(path.read_text())
def passed(label):
    receipt = read(OUT / (label + '.json'))
    assert receipt['exit_status'] == 0 and not receipt['timed_out'], label
    assert sha(OUT / receipt['output']) == receipt['output_sha256'], label
    return receipt
def same_inputs(label, paths):
    receipt = passed(label)
    for phase in ['source_before', 'source_after']:
        hashes = read(OUT / receipt[phase]['map'])
        for relative, path in paths.items():
            assert hashes[relative] == sha(path), (label, phase, relative)
    return {'receipt':label + '.json', 'inputs_verified':len(paths),
            'source_before':receipt['source_before'], 'source_after':receipt['source_after']}

def main():
    audited = []
    # Preserve every attempt, including actual diagnostics and failed expectations.
    commands = []
    for file in sorted(OUT.glob('*.json')):
        receipt = read(file)
        if not isinstance(receipt, dict) or 'requested_argv' not in receipt: continue
        assert sha(OUT / receipt['output']) == receipt['output_sha256'], file
        for phase in ['source_before', 'source_after']:
            hashes = read(OUT / receipt[phase]['map'])
            canonical = json.dumps(hashes,sort_keys=True,separators=(',',':')).encode()
            assert hashlib.sha256(canonical).hexdigest() == receipt[phase]['identity_sha256'], file
        assert (OUT / receipt['toolchain']).is_file(), file
        commands.append({'receipt':file.name, 'exit_status':receipt['exit_status'],
                         'output_sha256':receipt['output_sha256']})
    for name in ['g0-json-control','g1-vapor-release-profile','g1-root-release-profile','g1-root-repeat',
                 'g2-debug-build-import-fix','g2-debug-starter-macro-fix',
                 'g2-release-build-starter','g2-release-starter-tests',
                 'g2-public-consumer-run','g4-shipping-audit','g4-environment']:
        passed(name)
    compilation_inputs = {p.relative_to(ROOT).as_posix():p for folder in ['Sources','Tests']
                          for p in (ROOT / folder).rglob('*.swift')}
    compilation_inputs.update({name:ROOT / name for name in ['Package.swift','Package.resolved']})
    for label in ['g3-debug-acceptance-final','g3-release-acceptance']:
        audited.append(same_inputs(label,compilation_inputs))
        assert 'Test run with 28 tests in 6 suites passed' in (OUT / (label+'.log')).read_text()
    assert passed('g3-debug-acceptance-final')['source_before'] == passed('g3-release-acceptance')['source_before']
    example_inputs = dict(compilation_inputs)
    example_inputs = {k:v for k,v in example_inputs.items() if not k.startswith('Tests/')}
    example_inputs.update({p.relative_to(ROOT).as_posix():p for p in (ROOT/'Examples/VaporServer').rglob('*')
                           if p.is_file() and (p.suffix=='.swift' or p.name=='Package.resolved')})
    audited.append(same_inputs('g2-example-context-confidentiality',example_inputs))
    audited.append(same_inputs('g3-live-http-final',{'Scripts/http_witness.py':ROOT/'Scripts/http_witness.py'}))
    consumer = Path(read(OUT/'external-consumer.json')['package_path'])
    consumer_inputs = {'@package/'+p.relative_to(consumer).as_posix():p for p in consumer.rglob('*')
                       if p.is_file() and (p.suffix=='.swift' or p.name=='Package.resolved')}
    audited.append(same_inputs('g2-public-consumer-mutable-response',consumer_inputs))
    audited.append(same_inputs('g2-public-consumer-run',consumer_inputs))
    template = ROOT/'Examples/PublicConsumer'
    assert (template/'Sources/PublicConsumer/Consumer.swift').read_bytes() == (consumer/'Sources/PublicConsumer/Consumer.swift').read_bytes()
    expected = (template/'Package.swift').read_text().replace('.package(path:"../..")', '.package(path:"'+str(ROOT)+'")')
    assert expected == (consumer/'Package.swift').read_text(), 'Independent package delta exceeds local locator'
    assert '@testable' not in (consumer/'Sources/PublicConsumer/Consumer.swift').read_text()
    assert 'PUBLIC CONSUMER PASS:' in (OUT/'g2-public-consumer-run.log').read_text()
    graphs = []
    for lane, package in [('root',ROOT),('example',ROOT/'Examples/VaporServer'),('consumer',consumer)]:
        output = OUT / ('graph-'+lane+'-final.json')
        result = subprocess.run([sys.executable,str(ROOT/'Scripts/verify_graph.py'),'--lane',lane,
            '--package',str(package),'--output',str(output)],capture_output=True,text=True)
        (OUT/('graph-'+lane+'-final.log')).write_text(result.stdout+result.stderr)
        assert result.returncode == 0, result.stderr
        graph = read(output); assert graph['checkout_count'] == 31
        graphs.append({'lane':lane,'lock_sha256':graph['lock_sha256'],'checkout_count':graph['checkout_count'],
                       'evidence':output.name})
    first = read(OUT/'graph-root-first.json'); repeated = read(OUT/'graph-root-repeat.json')
    assert first['lock_sha256'] == repeated['lock_sha256'] == sha(ROOT/'Package.resolved')
    assert first['checkouts'] == repeated['checkouts'] == read(OUT/'graph-root-final.json')['checkouts']
    http = read(OUT/'HTTP_RECEIPTS.json')
    assert http['status']=='passed' and len(http['receipts'])==60 and http['outside_repository']
    assert http['concurrent_successes']==16 and http['independent_failure']
    assert http['owned_encoding_elements_before_cancellation']==512
    assert http['server_logs_confidential'] and http['transport_failure_category_verified']
    assert sha(OUT/http['server_log']) == http['server_log_sha256']
    assert sha(OUT/'lanes/example/scratch/out/Products/Debug/VaporJSONExample') == http['binary_sha256']
    cleanup = read(OUT/'consumer-build-cleanup.json')
    assert sha(Path(cleanup['retained_executable'])) == cleanup['binary_sha256']
    native = {'status':'passed','commands_verified':commands,'compilation_inputs_verified':audited,
              'graphs':graphs,'debug_test_functions':28,'release_test_functions':28,'suites':6,
              'invocations_per_configuration':36,'http_witnesses':60,
              'consumer_binary_sha256':cleanup['binary_sha256'],'demo_binary_sha256':http['binary_sha256'],
              'scope':'Native evidence validation, not a new compilation or sanitizer/platform pass'}
    (OUT/'native-evidence-audit.json').write_text(json.dumps(native,indent=2)+'\n')
    print(json.dumps({key:native[key] for key in ['status','debug_test_functions','release_test_functions',
        'invocations_per_configuration','http_witnesses','consumer_binary_sha256','demo_binary_sha256']},indent=2))

if __name__=='__main__': main()
