"""Parse the actual workflow before a verified commit can leave the workstation."""
from pathlib import Path
import shlex

import yaml


WORKFLOWS = Path(__file__).resolve().parents[2]/'.github'/'workflows'


def check_verify_workflow():
    workflow = yaml.safe_load((WORKFLOWS/'verify.yml').read_text(encoding='utf-8'))
    if not {'push','pull_request'} <= workflow['on'].keys():
        raise ValueError('Verify must cover pushes and pull requests')
    checks = workflow['jobs']['checks']
    if (checks['runs-on']!='${{ matrix.os }}' or
            not {'ubuntu-latest','windows-latest'} <= set(checks['strategy']['matrix']['os'])):
        raise ValueError('Verify must run on both Ubuntu and Windows')
    steps = [step for step in checks['steps'] if 'run' in step]
    if checks.get('continue-on-error') or any(step.get('continue-on-error') for step in steps):
        raise ValueError('Verification failures must be reported')
    commands = [shlex.split(step['run']) for step in steps]
    installer, = [c for c in commands if c[:4] == ['python','-m','pip','install']]
    required = {'--require-hashes','--only-binary=:all:','--no-deps'}
    if not required<=set(installer) or installer[installer.index('-r')+1]!='scripts/verify-installer.txt':
        raise ValueError('Verify must use the hash-locked installer wheels')
    if commands.index(installer)>=commands.index(['python','scripts/verify_release.py','--ci']):
        raise ValueError('Verify must prepare the locked installer before running the checks')


if __name__=='__main__':
    check_verify_workflow()
    print('Verify workflow, targets and installer command validated.')
