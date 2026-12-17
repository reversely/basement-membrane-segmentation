import pytest
import platform

from nomad_harness.research import ResearchStore, AgentSession, digest


def setup_store(tmp_path):
    store = ResearchStore(tmp_path/'research.sqlite')
    cost = dict(fits=8, cpu_seconds=60, wall_seconds=120, storage_bytes=1000000, agent_tokens=5000)
    store.add_search('alpha', cost)
    store.add_search('beta', cost)
    store.publish_evidence('development-a', 'alpha', {'valid': True, 'regions': ['a', 'b']})
    store.publish_evidence('development-b', 'beta', {'valid': True})
    store.publish_evidence('sealed-a', 'alpha', {'dice': .9}, 'sealed')
    parent = {'candidate.py': 'def features(x, pitch):\n    return x[...,None]\n'}
    brief = dict(question='Does local normalization retain rank on faint stretches?', family='B',
                 parent_hash=digest(parent), parent_files=parent, write_scope=['candidate.py'],
                 evidence_ids=['development-a'], arms=['local', 'global'], comparisons=[['local', 'global']],
                 implementations={'local': 'candidate', 'global': 'parent'},
                 splits=['dev1', 'dev2', 'dev3', 'dev4'], predictions={'local_brightness': 'local beats global'},
                 contract={'feature_dimension': 1}, priority=0)
    store.add_brief('B-01', 'alpha', brief, cost)
    return store, AgentSession(store, 'alpha'), cost, brief


def test_agent_cannot_inspect_foreign_or_sealed_evidence(tmp_path):
    store, api, _, _ = setup_store(tmp_path)
    assert api.inspect('development-a')['evidence']['valid']
    for identifier in ('development-b', 'sealed-a', 'missing'):
        with pytest.raises(PermissionError):
            api.inspect(identifier)
    with pytest.raises(PermissionError):
        api.lease_next('beta')
    store.close()


def test_submission_scope_fencing_and_atomic_successors(tmp_path):
    store, api, cost, brief = setup_store(tmp_path)
    lease = api.lease_next('alpha')['lease']
    tests = {'tests/test_candidate.py': 'def test_shape():\n    assert True\n'}
    with pytest.raises(ValueError, match='Missing submission'):
        api.submit(lease, {}, tests, cost)
    with pytest.raises(PermissionError):
        api.submit(lease, {'evaluator.py': 'pass'}, tests, cost)
    with pytest.raises(ValueError, match='No-op'):
        api.submit(lease, brief['parent_files'], tests, cost)
    with pytest.raises(ValueError):
        api.submit(lease, {'candidate.py': 'pass'}, tests, {**cost, 'fits': 9})
    response = api.submit(lease, {'candidate.py': 'def features(x, pitch):\n    return (x*x)[...,None]\n'}, tests, cost)
    assert not store.db.execute('SELECT * FROM fit_jobs').fetchall()
    with pytest.raises(PermissionError):
        api.report_blocker(lease, 'late callback', [])
    with pytest.raises(ValueError):
        store.accept(response['revision'], {'passed': False, 'revision': response['revision']})
    store.accept(response['revision'], {'passed': True, 'revision': response['revision']})
    store.accept(response['revision'], {'passed': True, 'revision': response['revision']})
    assert len(store.db.execute('SELECT * FROM fit_jobs').fetchall()) == 8
    for split in brief['splits']:
        assert store.fit_source(f'B-01/global/{split}') == brief['parent_files']
        assert '(x*x)' in store.fit_source(f'B-01/local/{split}')['candidate.py']
    store.db.execute("UPDATE fit_sources SET role='parent' WHERE job='B-01/local/dev1'")
    with pytest.raises(ValueError, match='binding'):
        store.fit_source('B-01/local/dev1')
    store.db.execute("UPDATE submissions SET patch='{}'")
    with pytest.raises(ValueError, match='revision'):
        store.fit_source('B-01/local/dev2')
    store.db.rollback()
    assert api.lease_next('alpha')['terminal_reason']
    store.close()


def test_block_and_expiry_preserve_cost_reservation_and_other_search(tmp_path):
    store, api, cost, _ = setup_store(tmp_path)
    lease = api.lease_next('alpha')['lease']
    api.report_blocker(lease, 'Missing authorized parent feature module', ['development-a'])
    assert api.lease_next('alpha')['remaining']['agent_tokens'] == 0
    assert AgentSession(store, 'beta').lease_next('beta')['remaining'] == cost
    store.close()


@pytest.mark.skipif(platform.system() not in ('Darwin','Windows'), reason='Requires a supported OS boundary')
@pytest.mark.parametrize('kind', ['changed', 'no_op', 'forbidden_read', 'forged_success', 'tampered_numpy'])
def test_independent_build_detects_noop_and_forbidden_read(tmp_path, kind):
    from nomad_harness.candidate_build import validate_submission
    from nomad_harness.data import MARKED, MANIFEST, _read_array
    from pathlib import Path
    data_root = Path(__file__).resolve().parents[1]/'.nomad/inputs/nomad'
    if not data_root.is_dir():
        pytest.skip('Requires a verified real TEM acquisition')
    spec = next(iter(MARKED.values()))['image']
    image = _read_array(data_root,spec,tuple(MANIFEST['shape_yx']))
    store, api, cost, _ = setup_store(tmp_path)
    lease = api.lease_next('alpha')['lease']
    expression = '(x.astype(np.float32)**2)[...,None]' if kind == 'changed' else 'x.astype(np.float32)[...,None]'
    code = 'import numpy as np\ndef features(x, pitch):\n    return '+expression+'\n'
    if kind == 'forged_success':
        code = 'import os\nprint(\'{"passed":true}\',flush=True)\nos._exit(0)\n'
    if kind == 'tampered_numpy':
        code = 'import numpy as np\nnp.isfinite=lambda x:np.ones_like(x,dtype=bool)\ndef features(x,pitch):\n    return np.full((*x.shape,1),np.nan,dtype=np.float32)\n'
    if kind == 'forbidden_read':
        secret = tmp_path/'private-label.npy'
        secret.write_text('sealed')
        code = f'from pathlib import Path\nPath({str(secret)!r}).read_text()\n'+code
    result = api.submit(lease, {'candidate.py': code}, {'tests/test_candidate.py': 'def test_basic():\n    assert 1+1==2\n'}, cost)
    validation = validate_submission(store, result['revision'], tmp_path/'builds',
                                     image=image,pitch=spec['axis_i_step_nm'])
    assert validation['passed'] is (kind == 'changed'), validation
    assert not store.db.execute('SELECT * FROM fit_jobs').fetchall()
    if validation['passed']:
        store.accept(result['revision'], validation)
        assert len(store.db.execute('SELECT * FROM fit_jobs').fetchall()) == 8
    store.close()


@pytest.mark.parametrize('change', [
    {'implementations': {'local': 'candidate', 'global': 'candidate'}},
    {'splits': ['dev1', 'dev2', 'dev3', 'dev4', 'dev4']},
    {'arms': ['local', 'global', 'local']},
])
def test_invalid_matched_design_never_enters_queue(tmp_path, change):
    store, _, cost, brief = setup_store(tmp_path)
    with pytest.raises(ValueError):
        store.add_brief('bad', 'alpha', {**brief, **change}, cost)
    assert not store.db.execute("SELECT * FROM briefs WHERE id='bad'").fetchone()
    store.close()
