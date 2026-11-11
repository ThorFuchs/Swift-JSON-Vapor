#!/usr/bin/env python3
"""Controls for native safety preparation; fixtures do not claim native passes."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from ci_asan_inspect import validate_log
from ci_asan_http_verify import verify as verify_http
from ci_asan_verify_summary import validate as validate_summary
from ci_diagnostic_modules import materialize

ROOT=Path(__file__).absolute().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

class SafetyControls(unittest.TestCase):
    def test_linux_runtime_evidence_and_failure_rejection(self):
        p=ROOT/'Documentation/Release/RC1/LinuxASan-2026-10-30/Evidence/linux-x64-asan-runtime-proof.log'
        text=p.read_text(errors='replace');self.assertEqual(validate_log(text),{'tests':28,'suites':6})
        for altered in [text.replace('LeakSanitizer: checking for leaks',''),text+'\nERROR: AddressSanitizer: heap-use-after-free\n',text.replace('28 tests','0 tests'),text+'\nTest run with 1 tests in 1 suites passed\n',text+'\nwarning: Skipping XCTest discovery because indexing was disabled\n',text+'\nTest importantCase skipped after 0 seconds\n']:
            with self.assertRaises(ValueError):validate_log(altered)

    def test_macos_test_receipt_rejects_failure_or_tampering(self):
        d=ROOT/'Documentation/Release/RC1/ASan-2026-10-30';r=json.loads((d/'root-asan-xctest-loader-proof.json').read_text());log=(d/r['output']).read_bytes()
        self.assertEqual(validate_summary(r,log)['tests'],28)
        with self.assertRaises(ValueError):validate_summary({**r,'exit_status':1},log)
        with self.assertRaises(ValueError):validate_summary(r,log+b'tampered')

    def test_known_linux_default_xctest_leak_is_not_a_pass(self):
        d=ROOT/'Documentation/Release/RC1/LinuxASan-2026-10-30/Evidence';r=json.loads((d/'linux-x64-asan.json').read_text());log=(d/r['output']).read_bytes()
        self.assertNotEqual(r['exit_status'],0)
        self.assertIn(b'ERROR: LeakSanitizer',log)
        with self.assertRaises(ValueError):validate_summary(r,log)

    def test_real_macos_http_receipt_and_identity_rejection(self):
        d=ROOT/'Documentation/Release/RC1/HTTPHarness-2026-10-30'
        args=[d/'mac-asan-http-localhost.json',d/'HTTP/HTTP_RECEIPTS.json',d/'demo-asan-binary.json',d/'http-witness-loader.py.txt',d/'http-json-oracle.py.txt']
        self.assertEqual(verify_http(*args)['receipts'],60)
        with tempfile.TemporaryDirectory(prefix='jsonvapor-asan-oracle-') as tmp:
            bad=Path(tmp)/'oracle';bad.write_text('changed')
            with self.assertRaisesRegex(ValueError,'oracle identity'):verify_http(*args[:4],bad)

    def test_diagnostic_modules_bind_platform_build_and_reject_collisions(self):
        for kind in ['macos','linux']:
            with self.subTest(platform=kind),tempfile.TemporaryDirectory(prefix='jsonvapor-ci-modules-') as tmp:
                d=Path(tmp);scratch=d/'scratch';inter=scratch/'out/Intermediates.noindex'
                maps=inter/('GeneratedModuleMaps' if kind=='macos' else 'GeneratedModuleMaps-linux-x86_64');maps.mkdir(parents=True);(maps/'C.modulemap').write_text('fixture')
                if kind=='macos':origin=scratch/'out/Products/Debug';origin.mkdir(parents=True)
                else:origin=inter/'fixture.build/Debug-linux-x86_64/Module-t.build/Objects-normal/x86_64/Modules';origin.mkdir(parents=True)
                for name in ['JSON','JSONSchema','Vapor']:
                    p=origin/(name+'.swiftmodule')
                    if kind=='macos':p.mkdir();(p/'arm64.swiftmodule').write_text(name)
                    else:p.write_text(name)
                (d/'build.log').write_text('successful build')
                receipt={'exit_status':0,'timed_out':False,'lane_context':{'instrumentation':'none','configuration':'debug','platform':kind},'output':'build.log','output_sha256':sha(d/'build.log'),'lane_paths':{'scratch':str(scratch)}}
                path=d/'build.json';path.write_text(json.dumps(receipt));out=d/'modules';prov=d/'provenance.json'
                result=materialize(path,out,prov);self.assertTrue(result['copied_files']);self.assertEqual(result['source_build_receipt_sha256'],sha(path))
                if kind=='linux':
                    duplicate=inter/'other.build/Debug-linux-x86_64/Module-t.build/Objects-normal/x86_64/Modules';duplicate.mkdir(parents=True)
                    (duplicate/'JSON.swiftmodule').write_text('different')
                    with self.assertRaisesRegex(ValueError,'Conflicting module'):materialize(path,d/'collision',d/'collision.json')
                receipt['exit_status']=1;path.write_text(json.dumps(receipt))
                with self.assertRaises(ValueError):materialize(path,d/'bad',d/'bad.json')

    def test_safety_plan_rejects_sanitizer_suppression_environment(self):
        with tempfile.TemporaryDirectory(prefix='jsonvapor-ci-safety-plan-') as tmp:
            profile=ROOT/'Documentation/Qualification/V1/Profiles/linux.template.json'
            env=dict(os.environ,ASAN_OPTIONS='detect_leaks=0')
            p=subprocess.run([sys.executable,'-B',str(ROOT/'Scripts/ci_safety_qualify.py'),'--profile',str(profile),'--evidence-dir',tmp,'--lane','asan','--plan-only'],env=env,capture_output=True,text=True)
            self.assertNotEqual(p.returncode,0);self.assertIn('Inherited runtime override',p.stderr)

if __name__=='__main__':unittest.main()
