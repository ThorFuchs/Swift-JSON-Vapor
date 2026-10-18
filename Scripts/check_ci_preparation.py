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
        for job in doc['jobs'].values():
            assert job['if']=='${{ false }}' and job['timeout-minutes']<=90
            uses=[step for step in job['steps'] if 'uses' in step]
            for step in uses:
                assert re.fullmatch(r'actions/(checkout|upload-artifact)@[a-f0-9]{40}',step['uses'])
                repository,revision=step['uses'].split('@');key=repository.split('/')[1]
                assert evidence[key]['commit_sha_matches'] and evidence[key]['requested_revision']==revision
                if key=='checkout':assert step['with']['persist-credentials'] is False
                else:assert step['if']=='always()' and step['with']['path']=='ci-evidence/' and step['with']['if-no-files-found']=='error'
            runs='\n'.join(step.get('run','') for step in job['steps'])
            assert all(script in runs for script in ['ci_prepare_profile.py','ci_qualify.py','export_evidence.py'])
            if name=='native.yml':assert job['runs-on']=='xcode-27' and evidence['runner_labels']['xcode-27']
            else:
                assert job['container']['image']=='swift@'+evidence['image']['requested_digest']
                children={row['digest'] for row in evidence['image']['children']}
                for row in job['strategy']['matrix']['include']:
                    assert evidence['runner_labels'][row['runner']] and row['child'] in children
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
        plans.append({'platform':kind,'commands':len(plan['commands']),'native_execution':False})
    report={'status':'configuration-validated-not-executed','yaml_parser':'PyYAML '+yaml.__version__,
            'workflows':workflows,'recipe_plans':plans,'remote_dispatches':0,'native_ci_passes':0}
    (out/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
