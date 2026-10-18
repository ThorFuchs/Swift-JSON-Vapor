#!/usr/bin/env python3
"""Tooling checks only: synthetic Linux profile checks are not native Linux execution."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest

import qualify

ROOT=Path(__file__).absolute().parents[1]
MAC=json.loads((ROOT/'Documentation/Qualification/V1/Profiles/macos.json').read_text())
LINUX={'platform':'linux','architecture':'aarch64','package_manager':'/usr/bin/swift','compiler':'/usr/bin/swiftc'}

class PortableToolTests(unittest.TestCase):
    def test_explicit_native_profile_schema_and_rejection(self):
        self.assertEqual(qualify.validate_profile(MAC),'macos')
        self.assertEqual(qualify.validate_profile(LINUX,system='Linux',machine='aarch64',check_files=False),'linux')
        for profile,system,machine in [(LINUX,'Darwin','arm64'),(MAC,'Linux','aarch64'),
            (LINUX|{'sdk':'/placeholder'},'Linux','aarch64'),(LINUX|{'compiler':'relative'},'Linux','aarch64'),
            (LINUX,'Linux','x86_64')]:
            with self.assertRaises(ValueError): qualify.validate_profile(profile,system=system,machine=machine,check_files=False)

    def test_linux_child_environment_removes_apple_overrides(self):
        poisoned={key:'/Applications/Xcode.app/poison' for key in qualify.APPLE_ENV}
        poisoned.update(PATH='/Applications/Xcode.app/bin',SAFE_CONTEXT='kept')
        poisoned['DYLD_UNLISTED_OPTION']='must-not-leak'
        env,selected,removed=qualify.selected_environment(LINUX,poisoned)
        self.assertEqual(env['SWIFT_EXEC'],'/usr/bin/swiftc')
        self.assertTrue(all(key not in env for key in qualify.APPLE_ENV-{'SWIFT_EXEC'}))
        self.assertNotIn('/Applications',env['PATH']);self.assertEqual(env['SAFE_CONTEXT'],'kept')
        self.assertEqual(set(removed),qualify.APPLE_ENV|{'DYLD_UNLISTED_OPTION'})
        self.assertNotIn('DYLD_UNLISTED_OPTION',env)
        mac,_,_=qualify.selected_environment(MAC,poisoned)
        self.assertEqual(mac['SDKROOT'],MAC['sdk']);self.assertEqual(mac['PATH'],poisoned['PATH'])

    def test_configuration_and_instrumentation_cannot_be_mixed(self):
        self.assertEqual(qualify.lane_context(MAC,['python3','-c','print(42)'],ROOT)['configuration'],'debug')
        self.assertEqual(qualify.lane_context(MAC,['swiftc','-c','input.swift'],ROOT)['configuration'],'debug')
        ctx=qualify.lane_context(MAC,['swift','test','-c','debug','--sanitize','address'],ROOT)
        self.assertEqual(ctx['instrumentation'],'address')
        for command,instrument,config in [(['swift','test','--sanitize','address','--sanitize','thread'],'auto',None),
            (['swift','test'],'address',None),(['swift','build','-c','debug'],'none','release')]:
            with self.assertRaises(ValueError): qualify.lane_context(MAC,command,ROOT,instrument,config)

    def test_recorder_cli_keeps_paths_receipts_and_serialization(self):
        with tempfile.TemporaryDirectory(prefix='v1-recorder-check-') as directory:
            folder=Path(directory);evidence=folder/'evidence';artifacts=folder/'objects'
            base=[sys.executable,str(ROOT/'Scripts/qualify.py'),'--profile',str(ROOT/'Documentation/Qualification/V1/Profiles/macos.json'),
                  '--wave','V1-test','--evidence-dir',str(evidence),'--artifacts-dir',str(artifacts),'--lane','checked']
            def invoke(label,extra=None):
                return subprocess.run([*base,'--label',label,*(extra or []),'--','/usr/bin/true'],capture_output=True,text=True,timeout=60)
            first=invoke('first');self.assertEqual(first.returncode,0,first.stdout+first.stderr)
            receipt=json.loads((evidence/'first.json').read_text());saved=(evidence/'first.json').read_bytes()
            self.assertEqual(receipt['lane_paths']['scratch'],str(artifacts/'checked/scratch'))
            self.assertEqual(receipt['environment']['SWIFT_EXEC'],MAC['compiler'])
            self.assertEqual(invoke('first').returncode,2)
            self.assertEqual((evidence/'first.json').read_bytes(),saved)
            self.assertEqual(invoke('wrong-lane',['--instrumentation','address']).returncode,2)
            bypass=subprocess.run([*base,'--label','path-bypass','--','swift','build',
                                   '--scratch-path='+str(folder/'unrecorded')],capture_output=True,text=True,timeout=60)
            self.assertEqual(bypass.returncode,2)
            self.assertIn('Recorder owns isolation flags',bypass.stderr)
            self.assertFalse((folder/'unrecorded').exists())
            with (evidence/'wave.lock').open('a') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                self.assertEqual(invoke('overlap').returncode,2)
            self.assertFalse((evidence/'overlap.json').exists())

    def test_capacity_abort_is_recorded_separately_from_test_failure(self):
        with tempfile.TemporaryDirectory(prefix='v1-capacity-check-') as directory:
            evidence=Path(directory)/'evidence'
            result=subprocess.run([sys.executable,str(ROOT/'Scripts/qualify.py'),'--label','capacity',
                '--evidence-dir',str(evidence),'--disk-floor-bytes',str(shutil.disk_usage(ROOT).total+1),
                '--disk-check-seconds','0.2','--',sys.executable,'-c','import time; time.sleep(10)'],
                capture_output=True,text=True,timeout=60)
            self.assertEqual(result.returncode,125,result.stdout+result.stderr)
            receipt=json.loads((evidence/'capacity.json').read_text())
            self.assertTrue(receipt['capacity_exhausted']);self.assertFalse(receipt['timed_out'])
            self.assertIn('SIGTERM to owned process group',receipt['termination_signals'])

if __name__=='__main__': unittest.main(verbosity=2)
