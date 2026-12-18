"""Verify the prospective study's admission and recovery against this machine's signed measurement."""
from argparse import Namespace
from contextlib import closing
import json

import pytest
from nomad_harness import study_meter,study_program,study_queue,study_release,study_supervisor
from nomad_harness.cli import profile_config
from nomad_harness.data import GROUPS,ROOT
from nomad_harness.ledger import Ledger
from nomad_harness.study_roles import Split


def test_prospective_registration_reopens_without_duplicate_work(tmp_path):
    root = ROOT/'.nomad'/'inputs'/'nomad'
    if not root.is_dir():
        pytest.skip('Audited source images are required')
    prepared = study_meter.prepare(profile_config(Namespace(profile='study',data_root=root)))
    if not (study_meter.HOME/study_meter.identity(prepared)/'timing.json').exists():
        pytest.skip('Run the protected role measurement on the current build')
    config = study_supervisor.bind(prepared)
    fresh = json.loads(json.dumps(config,allow_nan=False))
    profile = study_supervisor.measured(fresh)
    search = GROUPS[0]
    for _ in range(2):
        with closing(Ledger(tmp_path/'ledger.sqlite')) as ledger:
            ledger.init(tmp_path.name,fresh)
            queue = study_queue.Queue(ledger,fresh)
            assert study_program.start_next(queue,profile['receipt'])
            name = study_supervisor._next(queue)
            auth = queue.authorization(name)
            assert auth['phase']=='inner' and auth['search']==search
            assert len(auth['jobs'])==16 and ledger.counts()=={'queued':16}
            assert study_supervisor._grant_count(queue,name,auth)==sum(
                1+len(Split(**item['split']).targets) for item in auth['jobs'])
            assert all(spec['split']['fold']!=search for spec in auth['jobs'])
            limits = study_supervisor.remaining(queue,auth)
            assert 0<limits['wall_seconds']<fresh['max_wall_seconds']
            assert 0<limits['storage_bytes']<fresh['max_storage_gb']*10**9
            with pytest.raises(ValueError,match='five-search'):
                study_program.locks(queue)
            assert not study_release.replay(queue)['complete']
    print('Protected projection',fresh['allocation']['total'])
