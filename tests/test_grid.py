import json
from pathlib import Path

import numpy as np
import pytest

from nomad_harness.encoder import CORE, tile_origins, open_cache
from nomad_harness.grid_features import origins, seam_mask, OFFSETS, predict
from nomad_harness.grid_plan import discriminate
from nomad_harness.grid_evaluation import follow_up, evaluate_map, partition


def test_physical_tiling_covers_first_and_last_pixel_in_both_directions():
    shape = (2048,2048)
    assert origins(shape,0,CORE)==tile_origins(shape)
    for offset in OFFSETS:
        counts = np.zeros(shape,np.uint8)
        for y,x in origins(shape,offset,CORE):
            counts[max(y,0):y+CORE,max(x,0):x+CORE] += 1
        assert np.all(counts==1)
    seam = seam_mask(shape)
    assert seam[CORE,CORE] and seam[CORE+14,CORE//2] and not seam[CORE//2,CORE//2]


def test_lost_retrieval_alone_opens_grid_probe_on_real_measurements():
    root = Path(__file__).resolve().parents[1]/'artifacts/reports/inner01'
    records = json.loads((root/'mechanisms-evidence.json').read_text())
    controls = json.loads((root/'controls-evidence.json').read_text())
    worklists = json.loads((root/'review-evidence.json').read_text())
    observed = []
    for key,report in records.items():
        for fold,fields in report['fields'].items():
            rows = {}
            for field,methods in fields.items():
                row = rows[field] = dict(shift_E=controls[key]['fields'][fold][field]['shift_E'])
                for m in ('W','W+E'):
                    work = worklists[f"{report['search']}/{fold}/{m}/{field}.json"]
                    row[m] = dict(P=methods[m]['P'],R=methods[m]['0.02']['R'],F=methods[m]['0.02']['F'],
                                  Q10=work['results']['contrast']['summary']['Q10']['value'])
            finding = discriminate(rows)
            if finding['losses']==['Q10']:
                observed.append(finding)
    assert observed and any('G' in finding['actions'] for finding in observed)


def test_frozen_grid_interventions_require_the_prescribed_signs():
    assert follow_up(.1,-.1,.1,-.05,-.05)==['average','overlap']
    assert follow_up(-.1,.1,-.1,.05,-.05)==['average']
    assert follow_up(.1,0,.1,-.05,-.05)==['overlap']
    assert follow_up(None,-.1,.1,None,-.05)==[]


def test_archived_decisions_reconstruct_from_routes():
    from nomad_harness.grid_evaluation import summarize
    path = Path(__file__).resolve().parents[1]/'artifacts/reports/inner01/grid-evidence.json'
    data = json.loads(path.read_text())
    for name,plan in data.items():
        if not name.endswith('.plan.json'):
            continue
        search = plan['search']
        report = data.get(search+'/results.json')
        assert bool(report)==bool(plan['grid'])
        if not report:
            continue
        assert summarize(report['fields'],search)==report['evidence']
        for fold,fields in report['fields'].items():
            for field,part in fields.items():
                assert part['field']==field and fold!=search
                for result in part['scores'].values():
                    seam = np.array(part['route_seam'],dtype=bool)
                    values = np.array(result['choices'])
                    for zone,choices in [('interior',values[~seam]),('seam',values[seam])]:
                        assert result[zone]['routes']==len(choices)
                        assert result[zone]['P']==(choices.mean() if len(choices) else None)
    assert data['T28/results.json']['evidence']['actions']=={'average':[],'overlap':['T32']}
    assert data['T01/results.json']['evidence']['actions']=={'average':[],'overlap':[]}


def test_original_grid_preserves_native_score_and_geometry():
    from nomad_harness.data import study_field
    from nomad_harness.evidence import reference
    from nomad_harness.model_state import load_fitted
    root = Path(__file__).resolve().parents[1]/'.nomad/inner01'
    if not (root/'config.json').exists():
        pytest.skip('Needs measured development scores')
    config = json.loads((root/'config.json').read_text())
    plan_path = next((root/'grid').glob('*.plan.json'),None)
    if not plan_path:
        pytest.skip('Needs a grid evidence plan')
    plan = json.loads(plan_path.read_text())
    fold = sorted(plan['fields'])[0]
    field = sorted(plan['fields'][fold])[0]
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = reference(image,truth,pitch)
    zones = partition(ref,image.shape)
    tokens,_ = open_cache(config['encoder_cache'],image,config['encoder_identity'])
    archive = Path(__file__).resolve().parents[1]/'artifacts/reports/inner01'
    receipts = json.loads((archive/'inner-receipts.json').read_text())
    for method in ('E','W+E'):
        expected = plan['fields'][fold][field][method]
        receipt = receipts[f"inner/{plan['search']}/{fold}/{method}/0"]
        head = load_fitted(root/'objects'/(receipt['fitted_state_hash']+'.npz'),'study')
        score = predict(head,image,pitch,tokens)
        with np.load(root/'objects'/(expected['score']+'.npz'),allow_pickle=False) as saved:
            np.testing.assert_array_equal(saved[field],score)
        result = evaluate_map(score,receipt['threshold'],truth,ref,zones)
        for k in ('F','R','P'):
            assert expected[k]==result['whole'][k]
        for k in ('painted','predicted','intersection','skeleton','sites','routes'):
            assert result['whole'][k]==result['interior'][k]+result['seam'][k]
