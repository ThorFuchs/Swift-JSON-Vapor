#!/usr/bin/env python3
"""Local YAML/trust/recipe validation; never dispatches a workflow."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import yaml

ROOT=Path(__file__).absolute().parents[1]

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    out=args.output.absolute();out.mkdir(parents=True,exist_ok=True)
    evidence=json.loads((ROOT/'Documentation/Qualification/V1/CI_RESOURCE_PROVENANCE.json').read_text())['verified']
    workflows=[]
    for name in ['native.yml','linux.yml']:
        path=ROOT/'.github/workflows'/name;text=path.read_text();doc=yaml.safe_load(text)
        assert set(doc['on'])=={'workflow_dispatch'}
        assert doc['permissions']=={'contents':'read'}
        assert 'pull_request_target' not in text and 'secrets.' not in text and 'self-hosted' not in text
        for job_name,job in doc['jobs'].items():
            assert job['if']=='${{ false }}' and job['timeout-minutes']<=90
            assert job['env']['PYTHONOPTIMIZE']=='0'
            uses=[step for step in job['steps'] if 'uses' in step]
            for step in uses:
                assert re.fullmatch(r'actions/(checkout|upload-artifact)@[a-f0-9]{40}',step['uses'])
                repository,revision=step['uses'].split('@');key=repository.split('/')[1]
                assert evidence[key]['commit_sha_matches'] and evidence[key]['requested_revision']==revision
                if key=='checkout':assert step['with']['persist-credentials'] is False
                else:assert step['if']=='always()' and step['with']['path']=='ci-evidence/' and step['with']['if-no-files-found']=='error'
            runs='\n'.join(step.get('run','') for step in job['steps'])
            recipe='ci_safety_qualify.py' if job_name=='safety' else 'ci_qualify.py'
            assert all(script in runs for script in ['ci_prepare_profile.py',recipe,'export_evidence.py'])
            if job_name=='safety':
                assert job['strategy']['matrix']['lane']==(['diagnostics','asan','asan-demo'] if name=='native.yml' else ['diagnostics','asan'])
            if name=='native.yml':
                assert job['runs-on']=='xcode-27' and evidence['runner_labels']['xcode-27']
                assert job['env']['DEVELOPER_DIR']=='/Applications/Xcode_27.2.app/Contents/Developer'
                steps=job['steps']
                bootstrap=next(i for i,step in enumerate(steps) if 'ci_macos_toolchain_bootstrap.sh' in step.get('run',''))
                profile=next(i for i,step in enumerate(steps) if 'ci_prepare_profile.py' in step.get('run',''))
                assert bootstrap<profile and steps[bootstrap]['shell']=='bash'
                fallback=next(step for step in steps if step.get('name')=='Preserve bootstrap log if preparation fails')
                assert fallback['if']=='always()' and 'CI-BOOTSTRAP' in fallback['run']
                subprocess.run(['bash','-n',str(ROOT/'Scripts/ci_macos_toolchain_bootstrap.sh')],check=True)
                mac_inputs=json.loads((ROOT/'Scripts/CIInputs/macos-arm64-27.2.json').read_text())
                bootstrap_text=(ROOT/'Scripts/ci_macos_toolchain_bootstrap.sh').read_text()
                for key in ['installer_url','installer_sha256','installer_signer','package_manager_sha256','package_manager_child_sha256']:
                    assert mac_inputs[key] in bootstrap_text
            else:
                assert job['container']['image']=='swift@'+evidence['image']['requested_digest']
                children={row['digest'] for row in evidence['image']['children']}
                rows=job['strategy']['matrix'].get('include',[])
                for row in rows:assert evidence['runner_labels'][row['runner']] and row['child'] in children
                if job_name=='safety':assert job['runs-on']=='ubuntu-24.04'
                else:assert [row['arch'] for row in rows]==['x86_64']
                linux_inputs=json.loads((ROOT/'Scripts/CIInputs/linux-x86_64-6.4.0.json').read_text())
                assert job['container']['image']=='swift@'+linux_inputs['image_index']
                assert (job['env']['QUALIFICATION_IMAGE_CHILD'] if job_name=='safety' else rows[0]['child'])==linux_inputs['image_child']
                inputs=ROOT/'Scripts/CIInputs/linux-x86_64-ubuntu-20261030'
                assert 'https://snapshot.ubuntu.com/ubuntu/20261030T175000Z' in (inputs/'ubuntu.sources').read_text()
                for filename, count in [('signed-indexes.sha256',3),('packages.sha256',5),('python.sha256',1)]:
                    entries=(inputs/filename).read_text().splitlines()
                    assert len(entries)==count and all(re.fullmatch(r'[a-f0-9]{64}  .+',line) for line in entries)
                steps=job['steps']
                bootstrap=next(i for i,step in enumerate(steps) if 'ci_linux_python_bootstrap.sh' in step.get('run',''))
                profile=next(i for i,step in enumerate(steps) if 'ci_prepare_profile.py' in step.get('run',''))
                assert bootstrap<profile and steps[bootstrap]['shell']=='bash'
                fallback=next(step for step in steps if step.get('name')=='Preserve bootstrap log even if Python setup fails')
                assert fallback['if']=='always()' and 'CI-BOOTSTRAP' in fallback['run']
                subprocess.run(['bash','-n',str(ROOT/'Scripts/ci_linux_python_bootstrap.sh')],check=True)
        workflows.append({'path':str(path.relative_to(ROOT)),'yaml':'passed','trust_checks':'passed','execution':'disabled/unqualified'})
    plans=[]
    for kind,profile in [('macos','macos.json'),('linux','linux.template.json')]:
        directory=out/('plan-'+kind)
        command=[sys.executable,str(ROOT/'Scripts/ci_qualify.py'),'--profile',str(ROOT/'Documentation/Qualification/V1/Profiles'/profile),
                 '--evidence-dir',str(directory),'--plan-only']
        result=subprocess.run(command,capture_output=True,text=True,check=True)
        (out/(kind+'-plan.log')).write_text(result.stdout+result.stderr)
        plan=json.loads((directory/'CI_RECIPE.json').read_text());assert plan['status']=='plan-only' and not plan['native_execution']
        labels={command[command.index('--label')+1] for command in plan['commands'] if '--label' in command}
        assert labels=={'ci-debug','ci-debug-graph','ci-release','ci-release-graph','ci-consumer-resolve',
            'ci-consumer-build','ci-consumer-bin-path','ci-consumer-run','ci-consumer-graph',
            'ci-demo-build','ci-demo-bin-path','ci-demo-http','ci-demo-graph'}
        for command in plan['commands']:
            if '--label' in command:
                assert command[command.index('--min-free-bytes')+1]=='4500000000'
                assert command[command.index('--disk-floor-bytes')+1]=='2500000000'
        plans.append({'platform':kind,'commands':len(plan['commands']),'native_execution':False})
    safety_plans=[]
    for kind,profile,lanes in [('macos','macos.json',['diagnostics','asan','asan-demo']),('linux','linux.template.json',['diagnostics','asan'])]:
        for lane in lanes:
            directory=out/('safety-'+kind+'-'+lane)
            command=[sys.executable,str(ROOT/'Scripts/ci_safety_qualify.py'),'--profile',str(ROOT/'Documentation/Qualification/V1/Profiles'/profile),
                     '--evidence-dir',str(directory),'--lane',lane,'--plan-only']
            result=subprocess.run(command,capture_output=True,text=True,check=True)
            (out/('safety-'+kind+'-'+lane+'.log')).write_text(result.stdout+result.stderr)
            plan=json.loads((directory/'CI_SAFETY_RECIPE.json').read_text());assert plan['status']=='plan-only' and not plan['native_execution']
            commands=plan['commands'];assert commands and not any('--disable-xctest' in command or 'thread' in command for command in commands)
            if lane=='asan':
                test_command=next(command for command in commands if '--label' in command and command[command.index('--label')+1]=='ci-asan-tests')
                assert '--disable-index-store' not in test_command and '--sanitize' in test_command and 'address' in test_command
            for command in commands:
                if '--label' in command:
                    assert command[command.index('--min-free-bytes')+1]=='4500000000'
                    assert command[command.index('--disk-floor-bytes')+1]=='2500000000'
            safety_plans.append({'platform':kind,'lane':lane,'commands':len(commands),'native_execution':False})
    report={'status':'configuration-validated-not-executed','yaml_parser':'PyYAML '+yaml.__version__,
            'workflows':workflows,'recipe_plans':plans,'safety_plans':safety_plans,'remote_dispatches':0,'native_ci_passes':0}
    (out/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
