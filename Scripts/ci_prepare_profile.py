#!/usr/bin/env python3
"""Fail-closed native CI profile discovery; does not install or substitute tools."""
import argparse
import json
from pathlib import Path
import platform
import shutil
import subprocess
import qualify

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--platform',choices=['macos','linux'],required=True)
    ap.add_argument('--architecture',required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    expected='Darwin' if args.platform=='macos' else 'Linux'
    assert platform.system()==expected and qualify.architecture(platform.machine())==qualify.architecture(args.architecture)
    profile={'name':'discovered-native-ci-'+args.platform,'platform':args.platform,'architecture':args.architecture}
    if args.platform=='macos':
        toolchains=[Path.home()/'Library/Developer/Toolchains',Path('/Library/Developer/Toolchains')]
        candidates=[p/'swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift' for p in toolchains]
        candidates=[p for p in candidates if p.is_file()]
        assert len(candidates)==1,'Explicit installed 6.4.0 RELEASE PM required; no ambient Xcode-PM fallback'
        developer=Path(subprocess.check_output(['xcode-select','-p'],text=True).strip())
        compiler=developer/'Toolchains/XcodeDefault.xctoolchain/usr/bin/swiftc'
        sdk=subprocess.check_output(['xcrun','--show-sdk-path'],text=True).strip()
        version=subprocess.check_output(['xcodebuild','-version'],text=True)
        assert 'Xcode 27.2' in version,'The selected four-role recipe needs Xcode 27.2'
        profile.update(package_manager=str(candidates[0]),compiler=str(compiler),developer_dir=str(developer),sdk=sdk,
                       pm_libraries=str(developer/'Toolchains/XcodeDefault.xctoolchain/usr/lib/swift/pm'))
    else:
        pm=shutil.which('swift');compiler=shutil.which('swiftc');assert pm and compiler
        # Keep swiftc as the driver entry point, including when it is a symlink.
        profile.update(package_manager=str(Path(pm).absolute()),compiler=str(Path(compiler).absolute()))
    qualify.validate_profile(profile)
    env,_,_=qualify.selected_environment(profile,__import__('os').environ)
    for role in ['package_manager','compiler']:
        text=subprocess.check_output([profile[role],'--version'],env=env,text=True)
        assert 'Swift version 6.4' in text,'Only identified Swift 6.4 tools qualify this recipe'
    args.output.parent.mkdir(parents=True,exist_ok=True)
    assert not args.output.exists();args.output.write_text(json.dumps(profile,indent=2)+'\n')
    print(json.dumps(profile,indent=2))

if __name__=='__main__':main()
