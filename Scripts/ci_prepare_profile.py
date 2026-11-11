#!/usr/bin/env python3
"""Fail-closed native CI profile discovery; does not install or substitute tools."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import qualify

ROOT = Path(__file__).absolute().parents[1]

def require(condition, message):
    if not condition: raise ValueError(message)

def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def verify_inputs(profile, expected):
    for role, key in [('package_manager', 'package_manager_sha256'), ('compiler', 'compiler_sha256')]:
        if digest(profile[role]) != expected[key]: raise ValueError('CI tool identity mismatch: '+role)
    child = Path(profile['package_manager']).parent / 'swift-package'
    if digest(child) != expected['package_manager_child_sha256']: raise ValueError('CI tool identity mismatch: swift-package')
    if profile['platform'] == 'macos':
        if digest(Path(profile['sdk'])/'SDKSettings.json') != expected['sdk_settings_sha256']:
            raise ValueError('CI SDK settings identity mismatch')
        base = Path(profile['pm_libraries'])
        actual = {str(p.relative_to(base)): digest(p) for directory in ['ManifestAPI', 'PluginAPI']
                  for p in sorted((base/directory).rglob('*')) if p.is_file()}
        if actual != expected['pm_libraries']: raise ValueError('CI SwiftPM libraries identity mismatch')

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--platform',choices=['macos','linux'],required=True)
    ap.add_argument('--architecture',required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    expected='Darwin' if args.platform=='macos' else 'Linux'
    require(platform.system()==expected and qualify.architecture(platform.machine())==qualify.architecture(args.architecture),
            'CI profile does not match host OS and architecture')
    profile={'name':'discovered-native-ci-'+args.platform,'platform':args.platform,'architecture':args.architecture}
    if args.platform=='macos':
        toolchains=[Path.home()/'Library/Developer/Toolchains',Path('/Library/Developer/Toolchains')]
        candidates=[p/'swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift' for p in toolchains]
        candidates=[p for p in candidates if p.is_file()]
        require(len(candidates)==1,'Explicit installed 6.4.0 RELEASE PM required; no ambient Xcode-PM fallback')
        developer=Path(os.environ.get('DEVELOPER_DIR') or subprocess.check_output(['xcode-select','-p'],text=True).strip())
        discovery_env = dict(os.environ)
        for key in ['SDKROOT', 'TOOLCHAINS', 'SWIFT_EXEC', 'SWIFTPM_CUSTOM_LIBS_DIR']:
            discovery_env.pop(key, None)
        discovery_env['DEVELOPER_DIR'] = str(developer)
        compiler=developer/'Toolchains/XcodeDefault.xctoolchain/usr/bin/swiftc'
        sdk=subprocess.check_output(['xcrun','--sdk','macosx','--show-sdk-path'],text=True,env=discovery_env).strip()
        version=subprocess.check_output(['xcodebuild','-version'],text=True,env=discovery_env)
        require(version.strip()=='Xcode 27.2\nBuild version 27B48','The selected four-role recipe needs Xcode 27.2 build 27B48')
        require(subprocess.check_output(['xcrun','--sdk','macosx','--show-sdk-version'],text=True,env=discovery_env).strip()=='27.2','The selected recipe needs the macOS 27.2 SDK')
        profile.update(package_manager=str(candidates[0]),compiler=str(compiler),developer_dir=str(developer),sdk=sdk,
                       pm_libraries=str(developer/'Toolchains/XcodeDefault.xctoolchain/usr/lib/swift/pm'))
    else:
        pm=shutil.which('swift');compiler=shutil.which('swiftc');require(pm and compiler,'Native Swift tools not found')
        # Keep swiftc as the driver entry point, including when it is a symlink.
        profile.update(package_manager=str(Path(pm).absolute()),compiler=str(Path(compiler).absolute()))
    qualify.validate_profile(profile)
    env,_,_=qualify.selected_environment(profile,__import__('os').environ)
    for role in ['package_manager','compiler']:
        text=subprocess.check_output([profile[role],'--version'],env=env,text=True)
        require('Swift version 6.4' in text,'Only identified Swift 6.4 tools qualify this recipe')
    expected=json.loads((ROOT/'Scripts/CIInputs'/('macos-arm64-27.2.json' if args.platform=='macos' else 'linux-x86_64-6.4.0.json')).read_text())
    if args.platform=='linux':
        require(qualify.architecture(args.architecture)=='x86_64','Linux ARM64 is deferred for RC1')
    verify_inputs(profile,expected)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    require(not args.output.exists(),'Profile output already exists');args.output.write_text(json.dumps(profile,indent=2)+'\n')
    print(json.dumps(profile,indent=2))

if __name__=='__main__':main()
