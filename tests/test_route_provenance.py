"""Portable chain and complete local derivation of the released curved library."""
from pathlib import Path

import pytest

from interplane import route_provenance as provenance, route_review
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read


@pytest.fixture(scope='module')
def proof():
    return provenance.verify()


def test_portable_library_keeps_the_source_decision(proof):
    folder = PROGRAMS/'route-opportunity'/'opportunity'/'followup'
    check = read(folder/'inputs.json')
    assert digest(check)==proof['inputs']
    assert proof['decision']==check['decision']=='defer'
    assert proof['review']==digest(read(folder/'review.json'))
    assert [x['evidence'] for x in proof['unknown']]==[
        a['evidence'] for a in check['classification']['inputs'] if a['origin']=='unknown']
    trial = PUBLIC/proof['trial']
    release = read(trial/'results.json')
    assert proof['barrier']==digest(release['results']['predictions'])
    assert set(proof['fields'])==set(MARKED)
    for f,rows in proof['fields'].items():
        assert set(rows)==set(GRIDS)
        for grid,row in rows.items():
            fold = proof['folds'][MARKED[f]['group']]
            assert f in fold['test'] and f not in fold['train']
            assert row['image']==MARKED[f]['image']['sha256_uint8_c_order']
            assert row['state']==digest(fold['states'])
            packet = release['results']['predictions'][f][grid]
            assert all(row[k]==packet[k] for k in ('input','geometry','sha256','competing','inventory'))


def test_label_free_replay_of_every_retained_packet(proof):
    trials = (proof['trial'],proof['source']['trial'],proof['late']['trial'])
    config = PRIVATE.parent/read(PUBLIC/trials[1]/'design.json')['study']/'config.json'
    if not config.exists() or not all((PRIVATE/t/'ledger.sqlite').is_file() for t in trials):
        pytest.skip('Requires original completed local prediction ledgers')
    root = Path(read(config)['data_root'])
    if not all((root/m['image']['path']).is_file() for m in MARKED.values()):
        pytest.skip('Requires all original acquired images')
    local = provenance.replay()
    route_review.validate_replay(proof,local)
    path = PROGRAMS/route_review.KIND/'check.json'
    if path.is_file():
        assert read(path)['replay']==local
    assert local['verification']==proof['receipt'] and local['barrier']==proof['barrier']
    assert local['packets']==len(MARKED)*len(GRIDS)
    for f,rows in proof['fields'].items():
        for grid,row in rows.items():
            item = local['fields'][f][grid]
            assert all(item[k]==row[k] for k in ('geometry','sha256','tips','competing'))
    print('Public',proof['receipt'],'replay',local['receipt'])


def test_reassess_only_the_library_source_with_the_original_unknowns(proof):
    root = PROGRAMS/route_review.KIND
    plan = read(root/'plan.json')
    assert route_review.ready(PROGRAMS/plan['policy']['predecessor'],plan)
    body,proposal,original = route_review.evidence(root)
    assert body['proof']==proof and plan['limits']['additional_fits']==0
    prior = read(PROGRAMS/'route-opportunity'/'opportunity'/'followup'/'inputs.json')['classification']
    unknown = [i for i in prior['inputs'] if i['origin']=='unknown']
    assert route_review.disposition(dict(prior,inputs=unknown),proposal,original)=='defer'
    with pytest.raises(ValueError,match='only the original'):
        route_review.disposition(prior,proposal,original)
    if (root/'assessment.json').exists():
        check = read(root/'check.json')
        assert check['evidence']==body
        item = route_review.verify(root,check,proposal,original)
        assert item['decision'] in ('eligible','defer','exclude')
        if item['decision']=='eligible':
            assert route_review.require(root)==digest(item)
        else:
            with pytest.raises(PermissionError):
                route_review.require(root)
