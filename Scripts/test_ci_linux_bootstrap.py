#!/usr/bin/env python3
"""Exercise the disabled Linux bootstrap with fake package-manager commands."""
import os
from pathlib import Path
import subprocess
import shutil
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name('ci_linux_python_bootstrap.sh')
INPUTS = SCRIPT.parent / 'CIInputs/linux-x86_64-ubuntu-20261030'


class BootstrapTests(unittest.TestCase):
    def run_bootstrap(self, fail_install=False, bad_index=False):
        with tempfile.TemporaryDirectory(prefix='jsonvapor-bootstrap-test-') as temporary:
            root = Path(temporary)
            bin_dir = root / 'bin'
            bin_dir.mkdir()
            inputs = root / 'Scripts/CIInputs/linux-x86_64-ubuntu-20261030'
            inputs.parent.mkdir(parents=True)
            shutil.copytree(INPUTS, inputs)
            scripts = {
                'apt-get': '#!/bin/sh\nprintf "%s\\n" "$*" >> "$BOOTSTRAP_FAKE_CALLS"\n'
                           'case " $* " in *" install "*) if [ "${BOOTSTRAP_FAKE_FAIL:-0}" = 1 ]; then echo simulated-install-failure; exit 7; fi;; esac\n',
                'dpkg': '#!/bin/sh\necho amd64\n',
                'python3': '#!/bin/sh\necho Python-test-only\n',
                'sha256sum': '#!/bin/sh\ncase "$1" in\n'
                             '/var/lib/apt/lists/*) if [ "${BOOTSTRAP_FAKE_BAD_INDEX:-0}" = 1 ]; then echo bad-index; else cat "$BOOTSTRAP_FAKE_INPUTS/signed-indexes.sha256"; fi;;\n'
                             './*) cat "$BOOTSTRAP_FAKE_INPUTS/packages.sha256";;\n'
                             '/usr/bin/python3.12) cat "$BOOTSTRAP_FAKE_INPUTS/python.sha256";;\n'
                             '*) exit 2;;\nesac\n',
                'dpkg-query': '#!/bin/sh\nprintf "fake-package\\t1\\tall\\n"\n',
                'rm': '#!/bin/sh\nexit 0\n',
            }
            for name, source in scripts.items():
                path = bin_dir / name
                path.write_text(source)
                path.chmod(0o755)
            env = dict(os.environ, PATH=str(bin_dir) + ':/usr/bin:/bin',
                       BOOTSTRAP_FAKE_CALLS=str(root / 'calls'),
                       BOOTSTRAP_FAKE_INPUTS=str(inputs),
                       BOOTSTRAP_FAKE_FAIL='1' if fail_install else '0',
                       BOOTSTRAP_FAKE_BAD_INDEX='1' if bad_index else '0')
            result = subprocess.run(['/bin/bash', str(SCRIPT)], cwd=root, env=env,
                                    capture_output=True, text=True, timeout=15)
            evidence = root / '.qualification/V1/CI-BOOTSTRAP'
            calls = (root / 'calls').read_text() if (root / 'calls').exists() else ''
            return result, calls, {
                p.name: p.read_text() for p in evidence.iterdir() if p.is_file()
            }

    def test_success_records_versions_and_exact_install_selection(self):
        result, calls, evidence = self.run_bootstrap()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('python3=3.12.3-0ubuntu2.1', calls)
        self.assertIn('python3.12=3.12.3-1ubuntu0.17', calls)
        self.assertIn('Python-test-only', evidence['bootstrap.log'])
        self.assertIn('fake-package', evidence['installed-packages.txt'])
        self.assertEqual(evidence['python-binary.sha256'], (INPUTS/'python.sha256').read_text())
        self.assertEqual(evidence['python-binary.sha256.txt'], (INPUTS/'python.sha256').read_text())
        self.assertEqual(evidence['packages.sha256.txt'], (INPUTS/'packages.sha256').read_text())

    def test_failed_install_preserves_log_and_returns_failure(self):
        result, calls, evidence = self.run_bootstrap(fail_install=True)
        self.assertEqual(result.returncode, 7, result.stdout + result.stderr)
        self.assertIn('simulated-install-failure', evidence['bootstrap.log'])
        self.assertNotIn('installed-packages.txt', evidence)

    def test_mismatched_signed_index_stops_before_install(self):
        result, calls, evidence = self.run_bootstrap(bad_index=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn(' install ', calls)
        self.assertIn('bad-index', evidence['signed-indexes.sha256'])


if __name__ == '__main__':
    unittest.main()
