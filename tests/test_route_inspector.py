"""Only genuine published contacts may be shown on a native drawing."""
from base64 import b64decode
import json
from pathlib import Path

import numpy as np
import pytest

from interplane.route_inspector import inspect_routes
from nomad_harness.data import MARKED, ROOT, study_field
from nomad_harness.trial_control import PRIVATE, PUBLIC, read


TRIAL = 'curved-route-opportunity'


def test_unpublished_routes_remain_sealed():
    if (PUBLIC/TRIAL/'results.json').exists():
        pytest.skip('Census already published')
    with pytest.raises(PermissionError):
        inspect_routes(ROOT,TRIAL,'T28','original')


def test_registered_native_contests():
    if not (PUBLIC/TRIAL/'results.json').exists():
        pytest.skip('Awaiting route publication')
    design = read(PUBLIC/TRIAL/'design.json')
    config = PRIVATE.parent/design['study']/'config.json'
    if not config.exists() or not all((PRIVATE/k/'ledger.sqlite').exists() for k in
                                       (TRIAL,design['source_trial'],design['inventory'])):
        pytest.skip('Requires the original local ledgers')
    base = Path(read(config)['data_root'])
    if not all((base/MARKED['T28'][k]['path']).exists() for k in ('image','drawing')):
        pytest.skip('Requires native T28')
    image,truth,pitch = study_field('T28',base)
    records = read(PUBLIC/TRIAL/'results.json')['results']['evaluations']
    for grid,summary in records['T28'].items():
        view = inspect_routes(ROOT,TRIAL,'T28',grid)
        json.dumps(view,allow_nan=False)
        assert view['summary']==summary and view['pitch_nm']==pitch
        assert len(view['choices'])==summary['competing']
        selected,crop = view['selected'],view['crop']
        assert selected['different']>0
        h,w = crop['height'],crop['width']
        l,t = crop['left'],crop['top']
        layers = {k:np.frombuffer(b64decode(v),np.uint8).reshape(h,w) for k,v in view['layers'].items()}
        np.testing.assert_array_equal(layers['image'],image[t:t+h,l:l+w])
        np.testing.assert_array_equal(layers['drawing'],truth[t:t+h,l:l+w])
        assert not np.any(layers['mask'] & layers['internal'])
        for points,n in zip(selected['added'],selected['hits'],strict=True):
            xy = np.asarray(points)-[l,t]
            assert len(xy)==selected['added_pixels']
            assert not layers['mask'][xy[:,1],xy[:,0]].any()
            assert layers['internal'][xy[:,1],xy[:,0]].sum()==n
        last = view['choices'][-1]
        assert inspect_routes(ROOT,TRIAL,'T28',grid,last['id'])['selected']['hits']==last['hits']
    for f,rows in records.items():
        for grid,row in rows.items():
            if not row['competing'] and (base/MARKED[f]['image']['path']).exists():
                view = inspect_routes(ROOT,TRIAL,f,grid)
                assert not view['choices'] and view['selected'] is view['layers'] is view['crop'] is None
                return
