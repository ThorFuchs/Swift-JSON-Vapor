#!/usr/bin/env python3
"""Read-only host preflight. Individual unavailable probes remain explicit."""
import json
import platform
from pathlib import Path
import shutil
import subprocess

profile = json.loads((Path(__file__).absolute().parents[1] / 'Documentation/Qualification/V0_5/TOOLCHAIN_PROFILE.json').read_text())
commands = [
    [profile['package_manager'], '--version'], [profile['package_manager'], 'package', '--version'],
    [profile['compiler'], '--version'],
    ['xcodebuild', '-version'], ['xcrun', '--show-sdk-path'],
    ['xcrun', '--show-sdk-version'], ['sw_vers'], ['uname', '-a'],
    ['sysctl', '-n', 'machdep.cpu.brand_string'],
    ['sysctl', '-n', 'hw.model', 'hw.memsize', 'hw.logicalcpu'],
    ['pmset', '-g', 'batt'], ['pmset', '-g', 'therm'],
    ['docker', 'version'], ['podman', 'version'], ['colima', 'status'],
]
print(json.dumps({'platform': platform.platform(), 'swift_executable': shutil.which('swift')}, indent=2))
for command in commands:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        print(json.dumps({'command': command, 'exit_status': result.returncode,
                          'stdout': result.stdout, 'stderr': result.stderr}, indent=2))
    except (OSError, subprocess.TimeoutExpired) as error:
        print(json.dumps({'command': command, 'unavailable': str(error)}))
