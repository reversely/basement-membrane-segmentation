import json

import pytest

from nomad_harness import dashboard
from nomad_harness.data import GROUPS
from nomad_harness.ledger import Ledger


def test_dashboard_hides_outer_receipt_and_denies_image(tmp_path, monkeypatch):
    root = tmp_path / '.nomad' / 'sealed'
    ledger = Ledger(root / 'ledger.sqlite')
    ledger.init('sealed', {'profile': 'study'})
    ledger.set_state('running')
    for group in GROUPS:
        ledger.lock_decision(group, 'W', 'fallback', {})
    key = ledger.enqueue('outer', 'T01', 'T01', 'W')
    ledger.db.execute("UPDATE jobs SET state='committed',receipt=?,artifact_hash='secret' WHERE key=?",
                      (json.dumps({'fields': {'T05': {'dice': .9}}}), key))
    ledger.db.commit()
    ledger.close()
    monkeypatch.setattr(dashboard, 'PROJECT', tmp_path)
    result = dashboard.read_run('sealed')
    assert not result['released']
    assert result['jobs'][0]['receipt'] is None
    assert result['jobs'][0]['artifact_hash'] is None
    with pytest.raises(PermissionError):
        dashboard.image_bytes('sealed', key, 'T05', 'image')


def test_dashboard_rejects_path_traversal():
    with pytest.raises(ValueError):
        dashboard.read_run('../config')


def test_trial_preview_requires_published_validation_field():
    from nomad_harness.image_progress import trial_overlay

    project = dashboard.PROJECT
    if not (project/'.nomad/trials/encoder-depth/ledger.sqlite').is_file() or not (
        project/'docs/progress/experiments/encoder-depth/results.json'
    ).is_file():
        pytest.skip('Needs a published real development trial')
    with pytest.raises(PermissionError):
        trial_overlay(project,'encoder-depth','T28',preview=True)
    assert trial_overlay(project,'encoder-depth','T46',preview=True).shape == (512,512,3)


def test_five_region_preview_tracks_recorded_release():
    from nomad_harness import image_progress

    project = dashboard.PROJECT
    name, field = 'five-course-weighting', 'T46'
    if not (project/'.nomad/trials'/name/'ledger.sqlite').is_file():
        pytest.skip('Needs the recorded five-region trial')

    try:
        rgb = image_progress.trial_overlay(project, name, field, preview=True)
    except PermissionError as exc:
        assert str(exc) in ('Comparison images require a published local result', 'Comparison is still sealed')
        return

    _, design, record, _ = image_progress.release(project, name)
    arm, filename = image_progress.candidate_format(design, record)
    assert record['results']['candidate'] == 'overlap-'+arm
    assert filename == 'overlap.npy'
    assert rgb.shape == (512,512,3)
    selected = image_progress.trial_overlay(project,name,field,preview=True,arm=record['results']['candidate'])
    assert (selected==rgb).all()
    with pytest.raises(PermissionError,match='Arm is outside the published comparison'):
        image_progress.trial_overlay(project,name,field,preview=True,arm=record['results']['reference'])


@pytest.mark.parametrize('operator',['five-combinations','objective-matrix'])
def test_fixed_combination_preview_uses_recorded_non_primary_arm(operator):
    from nomad_harness import image_progress

    project = dashboard.PROJECT
    for path in sorted((project/'docs/progress/experiments').glob('*/results.json')):
        if not (project/'.nomad/trials'/path.parent.name/'ledger.sqlite').is_file():
            continue
        record = image_progress.read(path)
        result = record['results']
        if not result.get('cases'):
            continue
        design = image_progress.read(path.with_name('registration.json'))['design']
        if design['operator']!=operator:
            continue
        arm = next((key for key in result['cases'] if key!=result['candidate']),None)
        if arm is None:
            continue
        field = next(iter(image_progress.candidate_fields(design,record,arm)))
        rgb = image_progress.trial_overlay(project,path.parent.name,field,preview=True,arm=arm)
        assert rgb.shape == (512,512,3)
        return
    pytest.skip('Needs a published five-region combination with a non-primary arm')


@pytest.mark.parametrize('name, field, arms', [
    ('loss-five-encoder-depth','T46',('overlap-penalty',)),
    ('loss-five-nonlinear-head-layout','T46',('overlap-penalty',)),
    ('foreground-five-nonlinear-head-grids','T46',('overlap-foreground',)),
    ('cofi-lung','T46',('coarse','area','extent','unpruned','source','protected')),
    ('contour-nonlinear-head','T46',('contour-tanh',)),
    ('fusion-encoder-depth','T46',('gate',)),
    ('controls-fusion-encoder-depth','T46',('adjacent',)),
    ('controls-fusion-encoder-depth-repeat','T46',('adjacent',)),
])
def test_preview_tracks_new_published_arms(name, field, arms):
    from nomad_harness import image_progress

    project = dashboard.PROJECT
    try:
        _, _, record, _ = image_progress.release(project,name)
    except PermissionError:
        pytest.skip('Needs the released result and its real local ledger')
    for arm in arms:
        rgb = image_progress.trial_overlay(project,name,field,preview=True,arm=arm)
        assert rgb.shape == (512,512,3)
        if arm==record['results']['candidate']:
            assert (image_progress.trial_overlay(project,name,field,preview=True)==rgb).all()
    with pytest.raises(PermissionError,match='Arm is outside the published comparison'):
        image_progress.trial_overlay(project,name,field,preview=True,arm='overlap-archive')


def test_replaced_attempts_keep_their_ledger_status_and_link_to_the_correct_result():
    from nomad_harness.desk import trial_status

    attempts = {item['id']:item for item in trial_status()}
    if not attempts:
        pytest.skip('Needs local trial ledgers')
    view = dashboard.overview()
    displayed = {item['id']:item for item in view['trials']}
    for original, revision in (
        ('loss-five-nonlinear-head', 'loss-five-nonlinear-head-layout'),
        ('foreground-five-nonlinear-head', 'foreground-five-nonlinear-head-grids'),
    ):
        if original not in attempts:
            continue
        item = displayed[original]
        assert attempts[original]['status'] == item['ledger_status'] == 'blocked'
        assert item['status'] == 'superseded'
        assert item['superseded_by'] == revision
        assert view['trial_topics'][original]['status'] == 'Superseded'
        assert view['trial_topics'][revision]['published']


def test_real_frozen_comparisons_include_only_unsealed_development_images():
    if not (dashboard.PROJECT/'.nomad/inner01/grid-actions/T28/overlap/results.json').is_file():
        pytest.skip('Needs a completed real map comparison')
    run = dashboard.read_run('inner01')
    assert not run['released']
    assert len(run['maps'])==sum(len(v) for k,v in run['regions'].items() if k!='T28')
    assert all(r['search']!=r['fold'] and r['phase']=='maps' for r in run['maps'])
    first = run['maps'][0]
    field = next(iter(first['receipt']['fields']))
    assert dashboard.image_bytes('inner01',first['key'],field,'errors').startswith(b'\x89PNG')
    review = dashboard.review_detail('inner01',first['key'],field)
    assert review['results']['contrast']['summary']['Q10']['value']==first['receipt']['fields'][field]['Q10']
    with pytest.raises(PermissionError):
        dashboard.review_detail('inner01',first['key'],'T28')


def test_progress_reader_ignores_only_unfinished_last_line(tmp_path):
    from nomad_harness.progress import latest_event, progress
    log = tmp_path/'operations'/'analysis.jsonl'
    with progress(tmp_path,'analysis','Analysis',3) as update:
        update(2,'Evaluating')
        assert dashboard.operations(tmp_path)[0]['status']=='running'
    with log.open('ab') as f:
        f.write(b'{"detail":"'+b'x'*6000)
    assert latest_event(log)['status']=='complete'
    with progress(tmp_path,'analysis','Analysis',3):
        assert latest_event(log)['status']=='running'
    assert dashboard.operations(tmp_path)[0]['done']==3
