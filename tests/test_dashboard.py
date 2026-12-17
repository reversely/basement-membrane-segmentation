import json

import numpy as np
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
    with pytest.raises(PermissionError):
        trial_overlay(project,'missing-trial','T46',preview=True)
    if not (project/'.nomad/trials/encoder-depth/ledger.sqlite').is_file() or not (
        project/'docs/progress/experiments/encoder-depth/results.json'
    ).is_file():
        pytest.skip('Needs a published real development trial')
    with pytest.raises(PermissionError):
        trial_overlay(project,'encoder-depth','T28',preview=True)
    assert trial_overlay(project,'encoder-depth','T46',preview=True).shape == (512,512,3)


def test_five_region_preview_uses_released_overlap_artifact(tmp_path, monkeypatch):
    from nomad_harness import image_progress
    from nomad_harness.encoder import sha256
    from nomad_harness.valency import digest

    name,arm,field = 'five-example','nonlinear-mix','T28'
    candidate = 'overlap-'+arm
    registration = {'design': {'operator':'five-region','search':'all','study':'overlap01',
                               'seed_offset':0,'arms':['linear',arm]}}
    root = tmp_path/'.nomad/trials'/name
    ledger = Ledger(root/'ledger.sqlite')
    ledger.init(name,registration)
    ledger.set_state('running')
    key = ledger.enqueue('predict','all','T28',arm+'-'+field)
    assert ledger.lease(key,'worker')
    attempt = root/'work'/key/'1'
    output = attempt/'artifacts'/'overlap.npy'
    output.parent.mkdir(parents=True)
    np.save(output,np.array([[1,0],[1,0]],dtype=np.float32))
    receipt = dict(key=key,registration=digest(registration),products={output.name:sha256(output)})
    receipt_path = attempt/'receipt.json'
    receipt_path.write_text(json.dumps(receipt),encoding='utf-8')
    assert ledger.commit(key,'worker',receipt_path,receipt)

    public = tmp_path/'docs/progress/experiments'/name
    public.mkdir(parents=True)
    (public/'registration.json').write_text(json.dumps(registration),encoding='utf-8')
    result = {'candidate':candidate,'fields':{field:{'thresholds':{candidate:.5},
              'metrics':{candidate:{'whole':{'painted':2,'predicted':2,'intersection':1,'dice':.5}}}}}}
    (public/'results.json').write_text(json.dumps(dict(registration=digest(registration),
        completed='2026-12-17T00:00:00Z',result_digest=digest(result),results=result)),encoding='utf-8')
    assert image_progress.trial_previews(tmp_path)=={}
    with pytest.raises(PermissionError):
        image_progress.trial_overlay(tmp_path,name,field,preview=True)
    ledger.set_state('complete')
    ledger.close()

    source = tmp_path/'.nomad/overlap01'
    source.mkdir()
    (source/'config.json').write_text(json.dumps({'data_root':str(tmp_path)}),encoding='utf-8')
    truth = np.array([[True,True],[False,False]])
    monkeypatch.setattr(image_progress,'study_field',lambda field,root:(np.zeros((2,2),dtype=np.uint8),truth,1))
    preview = image_progress.trial_previews(tmp_path)[field]
    assert (preview['trial'],preview['candidate'],preview['grid'],preview['dice'])==(name,arm,'overlap',.5)
    rgb = image_progress.trial_overlay(tmp_path,name,field,preview=True)
    assert rgb.tolist()==[[[37,230,169],[255,162,44]],[[234,85,138],[0,0,0]]]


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
