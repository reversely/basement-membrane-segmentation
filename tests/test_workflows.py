"""Parse the actual workflow before a verified commit can leave the workstation."""
from pathlib import Path
import shlex

import yaml


WORKFLOWS = Path(__file__).resolve().parents[1]/'.github'/'workflows'


def test_verify_workflow_runs_the_release_gate():
    workflow = yaml.safe_load((WORKFLOWS/'verify.yml').read_text(encoding='utf-8'))
    assert {'push','pull_request'} <= workflow['on'].keys()
    checks = workflow['jobs']['checks']
    assert checks['runs-on'] == '${{ matrix.os }}'
    assert {'ubuntu-latest','windows-latest'} <= set(checks['strategy']['matrix']['os'])
    assert not checks.get('continue-on-error')
    steps = [step for step in checks['steps'] if 'run' in step]
    assert all(not step.get('continue-on-error') for step in steps)
    commands = [shlex.split(step['run']) for step in steps]
    installer, = [c for c in commands if c[:4] == ['python','-m','pip','install']]
    assert {'--require-hashes','--only-binary=:all:','--no-deps'} <= set(installer)
    assert installer[installer.index('-r')+1] == 'scripts/verify-installer.txt'
    assert commands.index(installer) < commands.index(['python','scripts/verify_release.py','--ci'])
