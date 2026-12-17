"""Dashboard checks on the signed two-draw registration and its genuine native maps."""
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import image_progress as images
from nomad_harness.data import MARKED, ROOT, study_field
from nomad_harness.encoder import sha256
from nomad_harness.metrics import binary_metrics
from nomad_harness.trial_control import PRIVATE, PUBLIC, read


@pytest.fixture(scope='module')
def registration():
    path = PUBLIC/images.DIRECTIONAL/'registration.json'
    if not path.is_file():
        pytest.skip('Requires the signed directional comparison')
    return read(path)


def _image(design, field):
    config = ROOT/'.nomad'/design['study']/'config.json'
    if not config.is_file():
        pytest.skip('Requires the genuine development images')
    return study_field(field,Path(read(config)['data_root']))[:2]


def test_directional_arms_follow_registered_training_draws(registration):
    design = registration['design']
    options = images._directional_arms(design)
    assert {d['trial'] for d in design['draws']} == set(registration['inputs'])
    assert len(options) == 2*len(design['arms'])
    assert options[images._directional_key(design)] == (design['draws'][0],design['primary'])
    for draw in design['draws']:
        for method in design['arms']:
            assert options[f"draw-{draw['draw']}-{method}"] == (draw,method)


def test_pending_draws_have_no_cards_or_images(registration):
    design = registration['design']
    name = design['proposal']
    if (PUBLIC/name/'results.json').is_file():
        pytest.skip('The directional comparison has already been published')
    assert images.directional_preview_fields(ROOT,name) == {}
    assert all(card['trial']!=name for card in images.trial_previews(ROOT).values())
    for key in [None,*images._directional_arms(design)]:
        with pytest.raises(PermissionError,match='published local result'):
            images.trial_overlay(ROOT,name,design['guard'][-1],True,arm=key)


def test_frozen_references_link_to_the_original_products_and_training_cutoffs(registration):
    design = registration['design']
    field = design['guard'][-1]
    fold = MARKED[field]['group']
    _,truth = _image(design,field)
    for draw in design['draws']:
        source = registration['inputs'][draw['trial']]
        if not (PRIVATE/draw['trial']/'ledger.sqlite').is_file():
            pytest.skip('Requires the released local fusion ledgers')
        for method in (design['reference'],design['policy']['secondary']):
            score,whole = images._directional_source(ROOT,registration,draw,field,method)
            link = source['fields'][field]['sources'][method]
            assert sha256(Path(score.filename)) == link['sha256']
            assert score.dtype == np.float32 and not score.flags.writeable
            threshold = source['fits'][fold][method]['original']['threshold']
            counts = binary_metrics(score>=threshold,truth)
            assert all(whole[k]==counts[k] for k in ('painted','predicted','intersection'))
            if method==design['reference']:
                assert source['fields'][field]['single']['sha256'] == link['sha256']


def test_published_directional_overlays_use_only_deployed_native_masks(registration):
    design = registration['design']
    name = design['proposal']
    if not (PUBLIC/name/'results.json').is_file() or not (PRIVATE/name/'ledger.sqlite').is_file():
        pytest.skip('Awaiting the actual directional release and complete local artifacts')
    root,_,record,identity = images.release(ROOT,name)
    fields = record['results']['fields']
    cards = images.directional_preview_fields(ROOT,name)
    if not fields:
        assert record['results']['unresolved'] and not cards
        with pytest.raises(PermissionError):
            images.trial_overlay(ROOT,name,design['guard'][-1],True)
        return
    assert set(cards) == set(fields) == {f for f,m in MARKED.items() if m['group']!=design['search']}
    field = design['guard'][-1]
    card = cards[field]
    options = images._directional_arms(design)
    assert card['arm'] == card['candidate'] == images._directional_key(design)
    assert card['grid']=='native' and set(card['arms'])==set(options)
    image,truth = _image(design,field)
    receipt,_,folder = images.prediction_receipt(root,design,identity,field,card['arm'])
    for key,(draw,method) in options.items():
        original = draw['trial']
        deployed = fields[field][original]['deployed'][method]
        assert card['arms'][key] == dict(draw=draw['draw'],source_trial=original,method=method,
                                        **{k:deployed[k] for k in ('threshold','dice','precision','recall')})
        if method in (design['reference'],design['policy']['secondary']):
            prior,old,_,registration_id = images.release(ROOT,original)
            _,_,source = images.prediction_receipt(prior,old,registration_id,field,method)
            path = source/(method+'.npy')
        else:
            path = folder/(original+'-'+method+'.npy')
            assert receipt['products'][path.name] == sha256(path)
        native = np.load(path,mmap_mode='r',allow_pickle=False)>=deployed['threshold']
        actual = images.trial_overlay(ROOT,name,field,True,arm=key)
        stride = (len(image)+511)//512
        mask, marked = native[::stride,::stride],truth[::stride,::stride]
        expected = np.repeat(image[::stride,::stride,None],3,axis=-1)
        expected[mask & marked] = [37,230,169]
        expected[~mask & marked] = [255,162,44]
        expected[mask & ~marked] = [234,85,138]
        assert np.array_equal(actual,expected)
        if key==card['arm']:
            assert np.array_equal(actual,images.trial_overlay(ROOT,name,field,True))
    with pytest.raises(PermissionError):
        images.trial_overlay(ROOT,name,field,True,arm=design['primary'])
    excluded = next(f for f,m in MARKED.items() if m['group']==design['search'])
    with pytest.raises(PermissionError):
        images.trial_overlay(ROOT,name,excluded,True,arm=card['arm'])
