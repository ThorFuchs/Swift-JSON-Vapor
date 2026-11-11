#!/usr/bin/env python3
"""Exercise macOS bootstrap decisions using fake tools; never install a package."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT=Path(__file__).resolve().with_name('ci_macos_toolchain_bootstrap.sh')

class BootstrapTests(unittest.TestCase):
    def run_bootstrap(self, bad_hash=False, bad_signer=False):
        with tempfile.TemporaryDirectory(prefix='jsonvapor-macos-bootstrap-') as tmp:
            root=Path(tmp);bin_dir=root/'bin';bin_dir.mkdir()
            scripts={
                'curl':'#!/bin/sh\nwhile [ "$#" -gt 0 ]; do if [ "$1" = --output ]; then shift; echo fake > "$1"; exit 0; fi; shift; done; exit 1\n',
                'shasum':'#!/bin/sh\nif [ "$3" = -c ]; then cat >/dev/null; fi\nif [ "${FAKE_BAD_HASH:-0}" = 1 ]; then exit 1; fi\necho fake-hash\nexit 0\n',
                'pkgutil':'#!/bin/sh\nif [ "${FAKE_BAD_SIGNER:-0}" = 1 ]; then echo wrong-signer; else echo "Status: signed by a developer certificate issued by Apple for distribution"; echo "Notarization: trusted by the Apple notary service"; echo "Developer ID Installer: Swift Open Source (V9AUD2URP3)"; fi\n',
                'installer':'#!/bin/sh\necho invoked > "$FAKE_INSTALLER_MARKER"\n',
            }
            for name,content in scripts.items():
                p=bin_dir/name;p.write_text(content);p.chmod(0o755)
            env=dict(os.environ,PATH=str(bin_dir)+':/usr/bin:/bin',RUNNER_TEMP=str(root),
                     GITHUB_ACTIONS='true',RUNNER_OS='macOS',FAKE_INSTALLER_MARKER=str(root/'installed'),
                     FAKE_BAD_HASH='1' if bad_hash else '0',FAKE_BAD_SIGNER='1' if bad_signer else '0')
            p=subprocess.run(['/bin/bash',str(SCRIPT)],cwd=root,env=env,capture_output=True,text=True,timeout=15)
            evidence=root/'.qualification/V1/CI-BOOTSTRAP'
            return p.returncode,(root/'installed').exists(),{f.name:f.read_text() for f in evidence.iterdir() if f.is_file()}

    def test_verified_fake_package_reaches_only_fake_installer(self):
        status,invoked,evidence=self.run_bootstrap();self.assertEqual(status,0);self.assertTrue(invoked)
        self.assertIn('Swift Open Source',evidence['installer-signature.txt'])

    def test_bad_package_hash_prevents_installer(self):
        status,invoked,_=self.run_bootstrap(bad_hash=True);self.assertNotEqual(status,0);self.assertFalse(invoked)

    def test_wrong_signer_prevents_installer(self):
        status,invoked,_=self.run_bootstrap(bad_signer=True);self.assertNotEqual(status,0);self.assertFalse(invoked)

if __name__=='__main__':unittest.main()
