#!/usr/bin/env python3
"""Bind V1 native claims to actual final compiled inputs and retained command evidence."""
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).absolute().parents[1]
OUT=ROOT/'.qualification/V1'
ACCEPTED='1f6bd787680e843e853cf44283dafdbf640ff74a'
LOCK='39c1d6ce9303f163552975b79685861f0a95e165967e4413ba6c555e98faa1d6'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text())
def main():
    commands=[];compiled=[];test_counts={}
    for path in sorted(OUT.glob('*.json')):
        receipt=read(path)
        if not isinstance(receipt,dict) or 'requested_argv' not in receipt:continue
        assert sha(OUT/receipt['output'])==receipt['output_sha256'],path
        tool=OUT/receipt['toolchain'];assert tool.is_file()
        tool_data=read(tool)
        assert tool.name=='toolchain-'+hashlib.sha256(json.dumps(tool_data,sort_keys=True).encode()).hexdigest()+'.json'
        for phase in ['source_before','source_after']:
            mapping=read(OUT/receipt[phase]['map'])
            assert hashlib.sha256(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode()).hexdigest()==receipt[phase]['identity_sha256']
        for phase in ['locks_before','locks_after']:
            assert receipt[phase][str(ROOT/'Package.resolved')]['sha256']==LOCK
        commands.append({'receipt':path.name,'exit_status':receipt['exit_status'],
                         'timed_out':receipt['timed_out'],'capacity_exhausted':receipt.get('capacity_exhausted',False),
                         'instrumentation':receipt['lane_context']['instrumentation'],'output_sha256':receipt['output_sha256']})
    def passed(label):
        r=read(OUT/(label+'.json'));assert r['exit_status']==0 and not r['timed_out'],label;return r
    def inputs(label,folders,files,must_pass=True):
        receipt=passed(label) if must_pass else read(OUT/(label+'.json'))
        expected={name:sha(ROOT/name) for name in files}
        for folder in folders:
            expected.update({p.relative_to(ROOT).as_posix():sha(p) for p in (ROOT/folder).rglob('*.swift')})
        for phase in ['source_before','source_after']:
            mapping=read(OUT/receipt[phase]['map'])
            for name,digest in expected.items():assert mapping[name]==digest,(label,phase,name)
        before=read(OUT/receipt['source_before']['map']);after=read(OUT/receipt['source_after']['map'])
        compiled.append({'receipt':label+'.json','verified_final_input_hashes':expected,
                         'command_exit_status':receipt['exit_status'],
                         'all_recorded_source_changes_during_command':[name for name in sorted(before.keys()|after.keys()) if before.get(name)!=after.get(name)],
                         'note':'Full map includes evolving qualification scripts/docs. Listed command input files match final source in both phases. A blocked command does not imply every input compiled or any tests executed.'})
    for label in ['g1-mac-debug','g1-mac-release']:
        inputs(label,['Sources','Tests'],['Package.swift','Package.resolved'])
        log=(OUT/(label+'.log')).read_text()
        assert 'Test run with 28 tests in 6 suites passed' in log
        rows=re.findall(r'\bTest (?!run with )(.+?) (?:with (\d+) test cases )?passed after',log)
        assert len(rows)==28 and sum(int(count or '1') for _,count in rows)==36
        test_counts[label]={'functions':28,'suites':6,'invocations':36,'passed_functions':[name for name,_ in rows],
                            'vector_starts':[line for line in log.splitlines() if 'Test case passing ' in line]}
    inputs('g1-mac-demo-build',['Sources','Examples/VaporServer/Sources'],
           ['Package.swift','Package.resolved','Examples/VaporServer/Package.swift','Examples/VaporServer/Package.resolved'])
    inputs('g1-mac-tcp',[],['Scripts/http_witness.py'])
    inputs('g2-adapter-diagnostics',['Sources'],['Scripts/check_adapter_diagnostics.py'])
    passed('g1-tooling-final');assert 'Ran 5 tests' in (OUT/'g1-tooling-final.log').read_text()
    inputs('g5-tooling-final',[],['Scripts/qualify.py','Scripts/test_qualification_tools.py'])
    assert 'Ran 5 tests' in (OUT/'g5-tooling-final.log').read_text()
    passed('g4-ci-validation')
    safety={}
    for label in ['g2-mac-asan','g2-mac-asan-no-index','g2-mac-tsan']:
        if (OUT/(label+'.json')).exists():inputs(label,['Sources','Tests'],['Package.swift','Package.resolved'],False)
    address_label='g2-mac-asan-no-index' if (OUT/'g2-mac-asan-no-index.json').exists() else 'g2-mac-asan'
    for label,instrument in [(address_label,'address'),('g2-mac-tsan','thread')]:
        path=OUT/(label+'.json')
        if not path.exists():safety[instrument]={'status':'not-run'};continue
        receipt=read(path);assert receipt['lane_context']['instrumentation']==instrument
        assert ['--sanitize',instrument]==receipt['requested_argv'][receipt['requested_argv'].index('--sanitize'):receipt['requested_argv'].index('--sanitize')+2]
        if receipt['exit_status']==0:
            inputs(label,['Sources','Tests'],['Package.swift','Package.resolved'])
            assert 'Test run with 28 tests in 6 suites passed' in (OUT/(label+'.log')).read_text()
            artifact=read(OUT/('artifact-mac-'+('asan' if instrument=='address' else 'tsan')+'.json'))
            assert artifact['status']=='passed' and artifact['runtime_load_evidence']
            safety[instrument]={'status':'passed','functions':28,'suites':6,'invocations':36,
                                'binary_sha256':artifact['binary_sha256'],'loaded_runtimes':artifact['runtime_load_evidence']}
        else:safety[instrument]={'status':'blocked','exit_status':receipt['exit_status'],'capacity_exhausted':receipt.get('capacity_exhausted',False),'executed_tests':0,'receipt':path.name}
    http=read(OUT/'HTTP-MAC/HTTP_RECEIPTS.json');assert http['status']=='passed' and len(http['receipts'])==60
    assert http['outside_repository'] and http['concurrent_successes']==16 and http['independent_failure']
    assert http['owned_encoding_elements_before_cancellation']==512 and http['server_logs_confidential'] and http['transport_failure_category_verified']
    assert sha(OUT/'HTTP-MAC'/http['server_log'])==http['server_log_sha256']
    discovery=read(OUT/'demo-binary.json');artifact=read(OUT/'artifact-mac-demo.json')
    assert discovery['binary_sha256']==artifact['binary_sha256']==http['binary_sha256']
    diagnostics=read(OUT/'DIAGNOSTICS/RESULT.json');assert diagnostics['status']=='passed' and len(diagnostics['sources'])==5
    passed('g2-collections-control');passed('g2-collections-module-replay')
    replay=read(OUT/'TSAN_MODULE_REPRO/RESULT.json');assert replay['status']=='isolated'
    assert replay['commands'][0]['exit_status']==0 and replay['commands'][1]['matching_original_diagnostic']
    assert read(OUT/'g2-collections-thread.json')['exit_status']==1
    assert 'Invalid bitcast' in (OUT/'g2-collections-thread.log').read_text()
    passed('g4-ci-export-check');assert read(OUT/'CI_EXPORT_CHECK/RESULT.json')['status']=='passed'
    passed('g5-final-graphs')
    graphs=read(OUT/'FINAL_GRAPHS/RESULT.json');assert graphs['status']=='passed' and len(graphs['graphs'])==7
    ci=read(OUT/'CI_VALIDATION_RECORDED/RESULT.json')
    assert ci['native_ci_passes']==ci['remote_dispatches']==0
    assert all(row['native_execution'] is False for row in ci['recipe_plans'])
    assert sha(ROOT/'Package.resolved')==LOCK
    linux=read(OUT/'LINUX_AVAILABILITY.json')
    assert linux['native_linux_x86_64']==linux['native_linux_arm64']=='unavailable'
    assert linux['emulated_to_native_claim'] is False
    result={'status':'passed','accepted_v0_5':ACCEPTED,'root_lock_sha256':LOCK,'commands_verified':commands,
            'compilation_inputs_verified':compiled,'normal_debug':{'functions':28,'suites':6,'invocations':36},
            'normal_release':{'functions':28,'suites':6,'invocations':36},'executed_function_matrix':test_counts,'http_witnesses':60,
            'safety':safety,'diagnostics_scope':diagnostics['scope'],'linux':'unavailable; user confirmed no host',
            'ci':'resource/configuration validated locally; disabled and not executed',
            'mac_public_consumer':'Accepted V0.5 evidence preserved; no fresh V1 consumer execution claimed',
            'scope':'Evidence verification, not a new native build, Linux execution or CI pass'}
    (OUT/'native-evidence-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['status','normal_debug','normal_release','http_witnesses','safety','linux','ci']},indent=2))
if __name__=='__main__':main()
