import json
from pathlib import Path

import numpy as np

from nomad_harness.encoder import CORE, tile_origins
from nomad_harness.grid_features import origins, seam_mask, OFFSETS
from nomad_harness.grid_plan import discriminate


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
