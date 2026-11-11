#!/usr/bin/env python3
"""Synthetic controls for fail-closed CI tool and SwiftPM-library identities."""
import hashlib
from pathlib import Path
import tempfile
import unittest
import subprocess
import sys
from ci_prepare_profile import verify_inputs

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

class ToolIdentityTests(unittest.TestCase):
    def test_rejects_changed_binary_and_changed_or_extra_library(self):
        with tempfile.TemporaryDirectory(prefix='jsonvapor-ci-identities-') as tmp:
            root=Path(tmp); tools=root/'bin'; tools.mkdir()
            for name in ['swift','swiftc','swift-package']:(tools/name).write_text(name)
            sdk=root/'sdk';sdk.mkdir();(sdk/'SDKSettings.json').write_text('sdk')
            libs=root/'pm';(libs/'ManifestAPI').mkdir(parents=True);(libs/'PluginAPI').mkdir()
            library=libs/'ManifestAPI/libPackageDescription.dylib';library.write_text('library')
            profile={'platform':'macos','package_manager':str(tools/'swift'),'compiler':str(tools/'swiftc'),
                     'sdk':str(sdk),'pm_libraries':str(libs)}
            expected={'package_manager_sha256':sha(tools/'swift'),'compiler_sha256':sha(tools/'swiftc'),
                      'package_manager_child_sha256':sha(tools/'swift-package'),'sdk_settings_sha256':sha(sdk/'SDKSettings.json'),
                      'pm_libraries':{'ManifestAPI/libPackageDescription.dylib':sha(library)}}
            verify_inputs(profile,expected)
            (tools/'swift-package').write_text('altered')
            with self.assertRaisesRegex(ValueError,'swift-package'):verify_inputs(profile,expected)
            (tools/'swift-package').write_text('swift-package')
            library.write_text('altered')
            with self.assertRaisesRegex(ValueError,'libraries'):verify_inputs(profile,expected)
            library.write_text('library');(libs/'PluginAPI/unexpected').write_text('extra')
            with self.assertRaisesRegex(ValueError,'libraries'):verify_inputs(profile,expected)

    def test_required_checks_remain_active_under_optimized_python(self):
        result=subprocess.run([sys.executable,'-B','-O','-c','from ci_prepare_profile import require; require(False, "blocked")'],
                              cwd=Path(__file__).parent,capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('blocked',result.stderr)

if __name__=='__main__':unittest.main()
