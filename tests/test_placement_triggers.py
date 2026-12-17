"""Revisit genuine, already measured inner folds. No fitted model or trial is started."""
import gzip
import json
from statistics import mean

import pytest

from nomad_harness import placement_triggers as policy, smoothing
from nomad_harness.data import ROOT
from nomad_harness.trial_control import digest, read


ARCHIVE = ROOT/'artifacts'/'reports'/'inner01'
LOCAL = ROOT/'.nomad'/'inner01'


@pytest.fixture(scope='module')
def sources():
    return {k:read(ARCHIVE/(k+'.json')) for k in ('inner-receipts','retrieval-evidence',
                                                  'smoothing-evidence','smoothing-reviews')}


def inspect(sources, search, parent, scale):
    path = f'{search}/{parent}'
    report = sources['smoothing-evidence'][path+'/comparison.json']
    review = sources['smoothing-reviews'][f'{path}/{scale}/results.json']
    native = {x['job']:sources['inner-receipts'][x['job']] for x in report['sources'].values()}
    directory = LOCAL/'smooth-review'/path/scale
    if not directory.is_dir():
        pytest.skip('Requires the sealed inner01 proposal pools and profile records')
    observations = {}
    for fold,fields in report['fields'].items():
        archive = (LOCAL/'objects'/(report['sources'][fold]['score']+'.npz')).read_bytes()
        observations[fold] = {}
        for field in fields:
            key = f'{search}/{fold}/{parent}/{field}.json'
            with gzip.open(LOCAL/'smoothing'/path/f'{field}.json.gz', 'rt') as stream:
                profiles = json.load(stream)
            observations[fold][field] = policy.observe(
                search, fold, field, parent, scale, report=report, review=review, archive=archive,
                profiles=profiles, work=read(LOCAL/'review'/key), retrieval=sources['retrieval-evidence'][key],
                raw_pool=read((LOCAL/'review'/key).with_suffix('.proposals.json')),
                details=(directory/f'{field}.json.gz').read_bytes(), pool=read(directory/f'{field}.proposals.json'))
    return dict(report=report, review=review, native=native, observations=observations)


@pytest.mark.parametrize('search,parent,scale', [('T01','W','50'), ('T24','W+E','100'), ('T32','W','100')])
def test_smoothing_on_real_supports_preserves_shared_error_and_first_stage(sources, search, parent, scale):
    data = inspect(sources, search, parent, scale)
    decision = policy.eligibility(search, parent, scale, **data)
    original = data['report']['scales'][scale]['smoothing']
    review = data['review']['summary']
    assert decision['receipt'] == digest({k:v for k,v in decision.items() if k != 'receipt'})
    assert decision['actions'] == review['actions']
    assert not decision['questions'] and not decision['placement_eligible'] and not decision['new_fits']
    assert not decision['placement_ranking_eligible']
    assert all(decision['mean'][k] == v for k,v in {**original['mean'], **review['mean']}.items())
    for g,region in decision['regions'].items():
        assert region['stages_by_budget']['Q10'] == review['regions'][g]['stages']
        assert all(region['delta'][k] == original['regions'][g][k] for k in smoothing.ENDPOINTS)
        for f,row in decision['fields'][g].items():
            pair = row['comparison']
            assert pair['shared'] == original['shared_sites'][f]
            assert sum(map(len, pair['sites'].values())) == pair['shared']['eligible']
            if pair['shared']['shared']:
                assert pair['paired']['change']['selection_bias'] == 0
                assert pair['paired']['change']['total_bias'] == pytest.approx(pair['delta']['shared_placement_bias'])
            else:
                assert pair['delta']['Err'] is None and 'Err' in region['missing'][f]
            assert row['maps'][scale]['threshold'] == decision['calibration'][g]['smoothed']
            assert row['maps']['raw']['threshold'] == decision['calibration'][g]['raw']
    if search == 'T01':
        assert decision['mean']['Err'] is None and decision['mean']['dice'] > 0
        assert decision['fields']['T40']['T44']['comparison']['shared']['shared'] == 0
        assert decision['regions']['T40']['delta']['Err'] is None
    if search == 'T24':
        assert decision['regions']['T40']['stages']['first'] == 'search'
        assert decision['regions']['T28']['stages']['first'] == 'suppression'
        assert decision['regions']['T40']['delta']['Err'] > 0 and decision['regions']['T40']['delta']['Q10'] < 0
        assert not decision['regions']['T40']['reach_gain']
        assert decision['mean']['Err'] == mean(r['delta']['Err'] for r in decision['regions'].values())
    if search == 'T32':
        r = decision['regions']['T01']
        assert r['reach_gain'] and r['faint_gain_without_retrieval'] and not r['error_available']
        assert not r['trigger'] and r['stages']['first'] is None
        assert decision['pending'] == {'T01':['Err']}
    with pytest.raises(ValueError, match='authorization'):
        policy.effect(decision, observations=data['observations'])
    with pytest.raises(ValueError, match='support'):
        policy.eligibility(search, parent, next(x for x in policy.SCALES if x != scale), **data)
    first, second, *_ = data['native']
    crossed = dict(data['native'])
    crossed[first], crossed[second] = crossed[second], crossed[first]
    with pytest.raises(ValueError, match='Parent state'):
        policy.eligibility(search, parent, scale, **dict(data, native=crossed))
    crossed = {g:dict(rows) for g,rows in data['observations'].items()}
    crossed['T40']['T44'], crossed['T40']['T46'] = crossed['T40']['T46'], crossed['T40']['T44']
    with pytest.raises(ValueError, match='Mismatched field'):
        policy.eligibility(search, parent, scale, **dict(data, observations=crossed))
    crossed.pop(next(iter(decision['folds'])))
    with pytest.raises(ValueError, match='partition'):
        policy.eligibility(search, parent, scale, **dict(data, observations=crossed))


def test_development_archive_contains_no_qualifying_placement_result(sources):
    reviews = sources['smoothing-reviews']
    for key,report in sources['smoothing-evidence'].items():
        for scale,record in report['scales'].items():
            row = reviews[key.replace('comparison.json',scale+'/results.json')]
            summary = policy.smooth_review.summarize(row['fields'], record['smoothing']['regions'])
            assert not summary['actions']['M'] and summary == row['summary']
