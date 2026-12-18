"""Read-only feasibility of the signed, equal-area correspondence proposal.

The area contradiction is decidable from released integer counts. A separate
optional audit verifies local match records without constructing new winners,
drawing a permutation or reading target labels.
"""
from fractions import Fraction
from math import ceil, floor, isfinite, prod
from pathlib import Path
import re

import numpy as np

from nomad_harness import (encoder, five_models, grid_features, map_evidence, matrix_trial,
                           objective_design, trial_measure)
from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.evidence import area_cutoff
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, slug, source

from . import reference_maps, reference_projection as projection, reference_study, successor


# The registered R and F checks use the 0.02 endpoint (map_evidence.primary).
FIXED = Fraction('0.02')
LATE = 'overlap-late'


def _evidence(name):
    reg, r = objective_design.released(name)
    d = reg['design']
    if d['operator'] != 'reference-recognition' or d['branch'] != 'references':
        raise ValueError('Expected a published local reference comparison')
    folder = PUBLIC.parent/'cycles'/slug(d['cycle'])/d['branch']
    follows = folder/'followup'
    report = read(follows/'review.json')
    permission = successor.require(folder,name)
    item = read(folder/'interpretation.json')
    requests = read(follows/'queries.json')
    searches = [read(follows/(slug(q['id'])+'.json')) for q in requests]
    if (item['response_digest'] != digest(item['hypotheses'])
            or item['hypotheses']['queries'] != [q['arguments']['query'] for q in requests]
            or report['searches'] != [digest(s) for s in searches]
            or any(s['plan'] != digest(item) or s['query'] != q for s,q in zip(searches,requests))
            or d['assignment'] != digest(read(folder/'assignment.json'))):
        raise ValueError('Unbound interpretation, searches or assignment')
    proposal = report['review']
    bands = re.findall(r'\b(\d+(?:\.\d+)?)% of image pixels on each side\b',proposal['change'])
    repeats = re.findall(r'\b(\d+) predetermined permutations\b',proposal['control'])
    if (len(bands)!=1 or len(repeats)!=1 or not 0<Fraction(bands[0])<=50 or int(repeats[0])<1
            or 'median endpoint per region' not in proposal['control']
            or 'identical predicted area' not in proposal['prediction']):
        raise ValueError('Different band, permutation control or area requirement')
    for module in (reference_study,reference_maps,projection,encoder,grid_features,five_models,
                   map_evidence,trial_measure):
        path = Path(module.__file__)
        if source(path) != reg['sources'][path.name]:
            raise ValueError('Changed reference scoring source '+path.name)
    parents = {}
    for trial in (d['source_trial'],d['latest']):
        registration, result = objective_design.released(trial)
        if (dict(registration=digest(registration),result=digest(result)) != d['origin'][trial]
                or registration['inputs'] != reg['inputs'] or registration['encoder'] != reg['encoder']):
            raise ValueError('Changed baseline result, partition or encoder')
        parents[trial] = result
    proof = dict(trial=name,registration=digest(reg),outcome=digest(r),origin=d['origin'],
                 interpretation=digest(item),review=digest(report),inputs=permission,searches=report['searches'])
    return reg,r,parents[d['source_trial']],parents[d['latest']],proof,Fraction(bands[0])/100,int(repeats[0])


def _bounds(n):
    return dict(numerator=n.numerator,denominator=n.denominator,floor=floor(n),ceil=ceil(n))


def _capacity(pixels, selected, band):
    # Give the proposal every rounding advantage. This is an upper bound on
    # exchanges, not a choice of how a tied cutoff or noninteger band is split.
    outside = pixels-selected
    maximum = min(ceil(selected),ceil(outside))
    deficit = max(0,floor(band)-maximum)
    return dict(selected=_bounds(selected),unselected=_bounds(outside),
                maximum_exchanges=maximum,minimum_shortfall=deficit,feasible=deficit == 0)


def _area(rows, fraction):
    pixels = sum(m['pixels'] for m in rows)
    selected = sum(m['predicted'] for m in rows)
    band = pixels*fraction
    return dict(pixels=pixels,routes=sum(m['routes'] for m in rows),band=_bounds(band),
                deployed=_capacity(pixels,selected,band),fixed=_capacity(pixels,pixels*FIXED,band))


def _areas(reg,r,late,fraction):
    fields, regions = {}, {}
    for g in GROUPS:
        members = reg['inputs'][g]['test']
        rows = []
        for f in members:
            row = r['fields'][f]
            metrics = row['metrics'][LATE]
            m = metrics['whole']
            cutoff = late['calibration'][g]['late']['thresholds']['overlap']
            if (MARKED[f]['group'] != g or f in fields or not isfinite(cutoff)
                    or row['thresholds'][LATE] != cutoff or late['fields'][f]['thresholds'][LATE] != cutoff
                    or metrics != late['fields'][f]['metrics'][LATE]
                    or m['pixels'] != prod(MANIFEST['shape_yx']) or type(m['predicted']) is not int
                    or not 0 <= m['intersection'] <= m['predicted'] <= m['pixels']
                    or m['painted'] != MARKED[f]['drawing']['painted_pixels']):
                raise ValueError('Mismatched frozen classifier or native counts')
            rows.append(m)
            fields[f] = dict(_area([m],fraction),fold=g,threshold=cutoff,route_preference=m['P'])
        regions[g] = dict(_area(rows,fraction),fields=members)
        # Also bound the distinct convention of rounding in each image first.
        for mode in ('deployed','fixed'):
            regions[g][mode]['sum_field_shortfalls'] = sum(
                fields[f][mode]['minimum_shortfall'] for f in members)
    if set(fields) != set(MARKED):
        raise ValueError('Incomplete held panel')
    return dict(band_per_side=_bounds(fraction),fixed_fraction=_bounds(FIXED),
                field_order=list(fields),region_order=list(regions),fields=fields,regions=regions,
                all_routes_evaluable=all(v['routes'] > 0 and v['route_preference'] is not None
                                         for v in fields.values()),
                impossible=all(not v[mode]['feasible'] for table in (fields,regions)
                               for v in table.values() for mode in ('deployed','fixed')))


def _geometry():
    shape, stride = tuple(MANIFEST['shape_yx']), encoder.CORE//2
    token = grid_features.TOKEN
    views = grid_features.origins(shape,0,stride)
    start, end = encoder.RECIPE['token_crop']
    indices, frac = five_models.interpolation(encoder.CORE)
    if (not set(encoder.tile_origins(shape)) <= set(views)
            or any(y%token or x%token for y,x in views)
            or indices.min() < 0 or indices.max()+1 >= end-start or not np.all((frac>0)&(frac<1))):
        raise ValueError('Different query lattice or interpolation footprint')
    return dict(shape=list(shape),token_step_px=token,token_side=end-start,source_core_px=encoder.CORE,
                view_stride_px=stride,views=len(views),aligned_view_origins=True,
                tokens_per_view_pixel=4,classes_per_field=2)


def _queries(reg,r,parent,geometry):
    queries = {}
    if set(r['queries']) != set(MARKED) or set(r['references']) != set(GROUPS):
        raise ValueError('Missing fold bank or held trace')
    for f,q in r['queries'].items():
        g = MARKED[f]['group']
        fields = reference_maps.exclusion(reg['inputs'],g,f,False)
        banks = r['references'][g]
        pitch = MARKED[f]['image']['axis_i_step_nm']
        if (q['training'] is not False or q['fold'] != g or q['field'] != f or set(banks) != set(fields)
                or q['groups'] != {s:MARKED[s]['group'] for s in fields}
                or q['sources'] != {s:digest(banks[s]) for s in fields}
                or q['stride'] != geometry['view_stride_px'] or q['query_pitch_nm'] != pitch
                or q['matched_pitch'] != [s for s in fields if banks[s]['pitch_nm'] == pitch]
                or not re.fullmatch('[a-f0-9]{64}',q['trace'])):
            raise ValueError('Unverified held query, bank identity or acquisition scale')
        for s,b in banks.items():
            if (b['name'] != s or b['group'] != MARKED[s]['group'] or min(b['painted'],b['unmarked']) <= 0
                    or b['pitch_nm'] != MARKED[s]['image']['axis_i_step_nm']
                    or b['features'] != r['queries'][s]['features']
                    or any(b['features'] != parent['fits'][g][reg['design'][k]]['inputs'][s]['depth']
                           for k in ('baseline','alternate'))):
                raise ValueError('Source field, class or frozen block changed')
        queries[f] = dict(fold=g,trace=q['trace'],source_fields=len(fields),source_regions=len(set(q['groups'].values())),
                          same_pitch_sources=len(q['matched_pitch']),token_step_nm=pitch*geometry['token_step_px'],
                          prototypes=sum(b['painted']+b['unmarked'] for b in banks.values()),
                          support_samples=sum(b['rows'] for b in banks.values()),
                          minimum_terms_per_pixel=len(fields)*geometry['classes_per_field']*
                          geometry['tokens_per_view_pixel'])
    return queries


def _trace(path, banks, query):
    """Validate every archived field/class/token slot without recomputing any similarity."""
    shape, views, sources = projection._layout(MANIFEST['shape_yx'],query['stride'],banks,query['groups'])
    metadata = projection._metadata(shape,query['stride'],sources)
    supports = {s:np.diff(b.offsets) for s,b in banks.items()}
    slots = ties = terms = multi_pixel = 0
    with np.load(path,allow_pickle=False) as trace:
        if any(not np.array_equal(trace[k],v) for k,v in metadata.items()):
            raise ValueError('Different bank, view origin or source ordering')
        for i in range(len(views)):
            # _winners checks shapes, complete nonempty intervals, finite
            # cosine maxima in [-1,1], and one score per field/class/token.
            scores, offsets, winners = projection._winners(trace,i,len(sources))
            sizes = np.diff(offsets)
            slots += len(scores)
            terms += len(winners)
            ties += int(np.count_nonzero(sizes>1))
            within = np.ones(len(winners),dtype=bool)
            within[offsets[:-1]] = False
            if np.any((winners[1:] <= winners[:-1]) & within[1:]):
                raise ValueError('Duplicate or unordered tied match')
            side = projection._SIDE**2
            for j,(bank,_,_) in enumerate(sources):
                lo,mid,hi = offsets[2*j*side:(2*j+2)*side+1:side]
                ids = winners[lo:hi]
                if (ids.min() < 0 or ids.max() >= len(bank.labels)
                        or bank.labels[winners[lo:mid]].any() or not bank.labels[winners[mid:hi]].all()):
                    raise ValueError('Winner outside the recorded source field and class')
                multi_pixel += int(np.count_nonzero(supports[bank.field][ids]>1))
    return dict(views=len(views),similarity_slots=slots,tied_slots=ties,winner_entries=terms,
                entries_with_multiple_support_pixels=multi_pixel)


def _verify_local(reg,r,late,area):
    d = reg['design']
    artifacts = matrix_trial.committed(d['proposal'],{'bank','predict'})
    predictions = matrix_trial.committed(d['latest'],{'predict'})
    traces = {}
    for g in GROUPS:
        banks = {}
        for s,b in r['references'][g].items():
            folder, receipt = artifacts['bank',g,s]
            file = folder/'bank.npz'
            if receipt != b or file.is_symlink() or encoder.sha256(file) != b['bank']:
                raise ValueError('Changed reference bank')
            # load_bank verifies each row belongs to its exact top-left
            # 224-pixel core and preserves every sampled native flat index.
            bank = projection.load_bank(file)
            if (bank.field != s or bank.shape != tuple(MANIFEST['shape_yx'])
                    or bank.pitch_nm != b['pitch_nm'] or len(bank.indices) != b['rows']
                    or bank.labels.sum() != b['painted'] or (~bank.labels).sum() != b['unmarked']):
                raise ValueError('Different prototype membership')
            banks[s] = bank
        for f in reg['inputs'][g]['test']:
            directory, query = artifacts['predict',g,f]
            trace = directory/'nearest.npz'
            if query != r['queries'][f] or trace.is_symlink() or encoder.sha256(trace) != query['trace']:
                raise ValueError('Changed held correspondence trace')
            folder, parent = predictions['predict',g,'late-'+f]
            file = folder/'overlap.npy'
            if (any(parent[k] != v for k,v in late['calibration'][g]['late'].items())
                    or parent['features']['depth'] != query['features'] or file.is_symlink()):
                raise ValueError('Frozen classifier or feature identity changed')
            score = np.load(file,allow_pickle=False,mmap_mode='r')
            field = area['fields'][f]
            if (score.dtype != np.float32 or score.shape != tuple(MANIFEST['shape_yx'])
                    or np.count_nonzero(score >= field['threshold']) != field['deployed']['selected']['floor']):
                raise ValueError('Frozen deployed area changed')
            cutoff, weight = area_cutoff(score,float(FIXED))
            above, equal = int(np.count_nonzero(score>cutoff)),int(np.count_nonzero(score==cutoff))
            if not above <= FIXED*score.size <= above+equal:
                raise ValueError('Frozen equal-area ranking changed')
            traces[f] = dict(_trace(trace,banks,query),fixed_strictly_above=above,fixed_ties=equal,
                             fixed_tie_weight=weight,late_sha256=encoder.sha256(file))
    return traces


def audit(name='five-local-references', *, local=False):
    """Return a verifiable admission verdict. No ranking, control draw or efficacy measurement."""
    reg,r,parent,late,proof,fraction,repeats = _evidence(name)
    area = _areas(reg,r,late,fraction)
    geometry = _geometry()
    queries = _queries(reg,r,parent,geometry)
    missing = []
    if not area['all_routes_evaluable']:
        missing.append('evaluable_drawn_routes')
    traces = None
    if local:
        absent = [n for n in (name,reg['design']['latest']) if not (PRIVATE/n/'ledger.sqlite').is_file()]
        if absent:
            missing.extend('ledger/'+n for n in absent)
        else:
            traces = _verify_local(reg,r,late,area)
    # Area failure alone suffices. The other issues cannot make an
    # undersized foreground supply five percent of the native field.
    decision = 'infeasible' if area['impossible'] else 'defer'
    body = dict(decision=decision,executable=False,source=proof,area=area,geometry=geometry,queries=queries,
                available=dict(region_disjoint=True,regions=len(GROUPS),routes=area['all_routes_evaluable'],
                               held_traces=len(queries),local_verified=traces is not None),
                local_traces=traces,missing_inputs=missing,
                controls=dict(baseline=LATE,unchanged=True,permutations=repeats,within='reference image',
                              preserve=['match identity','similarity','image membership'],
                              statistic='median endpoint per region',executed=0),
                missing_decisions={
                    'winner':'No single reference image or class is chosen across signed class maxima.',
                    'views':'No reduction across the contributing tokens, overlapping views or exact ties.',
                    'coordinate':'Core origins and support sets exist. No individual matched location is selected.',
                    'displacement':'No shared displacement unit or distance rule for query pixels and source cores.',
                    'neighbors':'Eight neighbors are named. The comparison lattice and edge handling are unspecified.',
                    'permutation':'No exchange unit, coordinate assignment or predetermined sequence is registered.'})
    return dict(body,receipt=digest(body))
