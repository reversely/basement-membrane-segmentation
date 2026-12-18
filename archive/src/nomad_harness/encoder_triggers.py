"""Phase 5 G and N decisions from one evaluator-owned development search."""
import json
from math import isfinite
from statistics import mean

import numpy as np

from . import (capacity_control, controls as control_maps, encoder, evidence, fixed_board, geometry,
               grid_evaluation, grid_features, grid_plan, mechanisms, review_triggers)
from .data import GROUPS, MANIFEST, MARKED
from .ledger import digest_bytes
from .trial_control import digest


METHODS = ('W','E','W+E')
ROUTE_CHECKS = ('high_bend_P','low_overlap_P','shifted_P')
PARTS = ('whole','seam','interior')
REACH = ('R','F')
ENDPOINTS = ('dice','precision','recall','R','F','P','Q10',*ROUTE_CHECKS,
             'middle_recovery','chord_recovery','middle_minus_chord','chord_P')


def _seal(**values):
    return dict(values,receipt=digest(values))


def _verify(item):
    if item['receipt']!=digest({k:v for k,v in item.items() if k!='receipt'}):
        raise ValueError('Changed evaluator receipt')


def _hash(value):
    if not isinstance(value,str) or len(value)!=64 or any(c not in 'abcdef0123456789' for c in value):
        raise ValueError('A SHA-256 identity is required')
    return value


def _scope(search):
    if search not in GROUPS:
        raise ValueError('Unknown development search')
    return {g:capacity_control.split(search,g)[1] for g in sorted(set(GROUPS)-{search})}


def _complete(folds,data):
    if set(folds)!=set(data) or any(set(data[g])!=set(ids) for g,ids in folds.items()):
        raise ValueError('Incomplete or foreign validation partition')


def _mean(values):
    values = list(values)
    return mean(values) if values and None not in values else None


def _rate(v):
    if v is not None and (not isfinite(v) or not 0<=v<=1):
        raise ValueError('Invalid measured fraction')
    return v


def _partition(field,truth,ref,zones):
    seam = zones['seam']
    seam_sites = seam[tuple(ref['centres'].astype(int).T)]
    denominators = {}
    for part in PARTS:
        def inside(values):
            return np.ones_like(values) if part=='whole' else values if part=='seam' else ~values
        area = inside(seam)
        denominators[part] = dict(pixels=int(area.sum()),painted=int(truth[area].sum()),
                                  skeleton=int(ref['skeleton'][area].sum()),
                                  sites=int(((ref['strata']=='low') & inside(seam_sites)).sum()),
                                  routes=int(inside(zones['route_seam']).sum()))
    return _seal(field=field,ids=zones['ids'],route_seam=zones['route_seam'].tolist(),
                 seam=digest_bytes(seam.tobytes()),denominators=denominators)


def observe_routes(search,fold,field,*,truth,ref,scores,measurements,methods=METHODS):
    """Reduce verified native logits on the trusted evaluator side, exposing no pixels."""
    methods = tuple(methods)
    if (not methods or len(set(methods))!=len(methods) or not set(methods)<=set((*METHODS,'L'))
            or field not in _scope(search).get(fold,()) or set(scores)!=set(methods)
            or truth.dtype!=bool or list(truth.shape)!=MANIFEST['shape_yx']
            or int(truth.sum())!=MARKED[field]['drawing']['painted_pixels']
            or ref['pitch']!=MARKED[field]['image']['axis_i_step_nm']):
        raise ValueError('Wrong reference drawing, grid or development field')
    zones = grid_evaluation.partition(ref,truth.shape)
    partition = _partition(field,truth,ref,zones)
    arms = {}
    for m in methods:
        score,measured = scores[m],measurements[m]
        if score.shape!=truth.shape or score.dtype!=np.float32 or np.ptp(score)==0:
            raise ValueError('Expected a native nonconstant logit map')
        cutoff,tie = evidence.area_cutoff(score,.02)
        original = evidence.route_evidence(score,truth,ref,cutoff,tie)
        shifted = evidence.route_evidence(score,truth,ref,cutoff,tie,phase=.5)
        rows = original['records']
        weights = evidence.selection_weights(score,cutoff,tie)
        chord = geometry.average(weights,zones['points'][:,2]) if rows else []
        observed = dict(P=original['P'],shifted_P=shifted['P'],high_bend_P=original['high_bend_P'],
                        low_overlap_P=original['low_overlap_P'],chord_P=_mean(r['chord_preference'] for r in rows))
        if ([r['id'] for r in rows]!=zones['ids'] or cutoff!=measured['0.02']['cutoff']
                or original['eligible']!=measured['eligible'] or any(measured[k]!=v for k,v in observed.items())
                or float(weights[ref['skeleton']].mean())!=measured['0.02']['R']):
            raise ValueError('Route scores, equal area or reference changed')
        arms[m] = dict(score=_hash(measured['score_hash']),logits=digest_bytes(score.tobytes()),
                       observed=observed,preferences=[r['preference'] for r in rows],
                       counts=dict(P=len(rows),high_bend_P=sum(r['high_bend'] for r in rows),
                                   low_overlap_P=sum(r['mirror_paint']<.5 for r in rows),
                                   shifted_P=shifted['eligible']),
                       middle_recovery=_mean(r['middle_recovery'] for r in rows),
                       chord_recovery=_mean(float(v) for v in chord),
                       routes=digest(original),shifted=digest(shifted))
    return _seal(search=search,fold=fold,field=field,partition=partition,arms=arms)


def _review(search,g,f,m,measured,item):
    """Accept a signed review observation or the original review plus its retrieval trace."""
    key = f'inner/{search}/{g}/{m}/0'
    if 'receipt' not in item:
        raw,trace = item['work'],item['retrieval']
        if digest(raw)!=trace['receipt_hash']:
            raise ValueError('Unbound worklist and retrieval trace')
        item = review_triggers.observe(search,g,f,m,dict(measured,**measured['0.02']),dict(raw,**trace))
    _verify(item)
    observed = dict(measured,**measured['0.02'])
    if ((item['search'],item['fold'],item['field'],item['method'])!=(search,g,f,m)
            or item['source'].get('job',key)!=key or item['score']!=measured['score_hash']
            or any(item['metrics'][k]!=observed[k] for k in review_triggers.SEGMENTATION)
            or len(item['targets'])!=item['eligible']//4):
        raise ValueError('Wrong prediction, field or review denominator')
    result = item['results']['contrast']
    review_triggers._check_order(result,item['targets'],'contrast')
    return item,result['summary']['Q10']


def _fits(search,g,native):
    train,valid = capacity_control.split(search,g)
    fits = {}
    for m in METHODS:
        key = f'inner/{search}/{g}/{m}/0'
        row = native[key]
        if (row['method']!=m or row['fold']!=g or row['seed_offset']!=0 or row['train_fields']!=train
                or row['validation_fields']!=valid or set(row['fields'])!=set(valid)
                or not isfinite(row['threshold']) or 'E' in m and set(row['feature_cache_hashes'])!=set(train+valid)):
            raise ValueError('Unmatched development fit')
        fits[m] = dict(key=key,receipt=_hash(row['receipt_digest']),head=_hash(row['fitted_state_hash']),
                       threshold=row['threshold'],coordinates=_hash(row['coordinate_digest']),
                       runtime=_hash(row['runtime_digest']))
    if (len({v['coordinates'] for v in fits.values()})!=1 or len({v['runtime'] for v in fits.values()})!=1
            or native[fits['E']['key']]['feature_cache_hashes']!=native[fits['W+E']['key']]['feature_cache_hashes']):
        raise ValueError('Different training coordinates, runtime or encoder cache')
    return fits


def _field(search,g,f,measured,fit,native,reviews,controls,routes):
    missing = []
    methods,work = {},{}
    if routes is not None:
        _verify(routes)
        _verify(routes['partition'])
        if ((routes['search'],routes['fold'],routes['field'])!=(search,g,f)
                or routes['partition']['field']!=f or not set(METHODS)<=set(routes['arms'])<=set((*METHODS,'L'))):
            raise ValueError('Foreign route measurement')
    else:
        missing.extend(['middle_recovery','chord_recovery','route_subset_counts','skeleton_count'])
        if controls is None:
            missing.append('low_site_count')
    for m in METHODS:
        row = measured[m]
        counts = native[fit[m]['key']]['fields'][f]
        fixed_board.counts(counts)
        if (row['painted']!=MARKED[f]['drawing']['painted_pixels'] or any(row[k]!=v for k,v in counts.items())
                or (row['eligible']==0)!=(row['P'] is None)):
            raise ValueError('Unmatched native counts or routes')
        item,q = _review(search,g,f,m,row,reviews[m])
        work[m] = item
        values = {k:_rate(row['0.02'][k]) for k in REACH}
        values.update({k:_rate(row[k]) for k in ('P','chord_P',*ROUTE_CHECKS)})
        values.update(dice=row['dice'],precision=row['precision'],recall=row['recall'],Q10=_rate(q['value']))
        missing.extend(m+'.'+k for k,v in values.items() if v is None)
        if routes is not None:
            r = routes['arms'][m]
            if (r['score']!=row['score_hash'] or r['counts']['P']!=row['eligible']
                    or any(row[k]!=v for k,v in r['observed'].items())
                    or r['counts']!=routes['arms']['W']['counts']):
                raise ValueError('Mismatched route subsets or source')
            middle,chord = _rate(r['middle_recovery']),_rate(r['chord_recovery'])
            values.update(middle_recovery=middle,chord_recovery=chord,
                          middle_minus_chord=grid_plan.delta([chord],[middle]))
            if middle is None or chord is None:
                missing.append(m+'.middle_or_chord_recovery')
        methods[m] = dict(values,score=_hash(row['score_hash']),review=item['receipt'],
                          source=item['source'],worklist=q,routes=row['eligible'],
                          choices=digest(routes['arms'][m]['preferences']) if routes else None)
    for m in ('E','W+E'):
        review_triggers._paired(work['W'],work[m])
        if methods[m]['routes']!=methods['W']['routes']:
            raise ValueError('Different original route counts')
    if controls is not None:
        for name in ('shift_E','roll_W','roll_E','roll_W+E'):
            control = controls[name]
            if (control['routes']!=methods['W']['routes'] or control['low_sites']!=controls['shift_E']['low_sites']
                    or routes is not None and control['low_sites']!=routes['partition']['denominators']['whole']['sites']
                    or (control['low_sites']==0)!=(control['F'] is None)
                    or (control['routes']==0)!=(control['P'] is None)):
                raise ValueError('Changed half-field control strata')
            methods[name] = dict(control)
            for k in ('P','R','F'):
                if _rate(control[k]) is None:
                    missing.append(name+'.'+k)
    else:
        missing.append('shift_E')
    token = native[fit['E']['key']]['feature_cache_hashes'][f]
    contrasts = {'W+E vs '+m:{k:_difference({f:methods},'W+E',m,k) for k in ENDPOINTS} for m in ('W','E')}
    if controls is not None:
        for a,b in (('shift_E','W'),('W+E','shift_E')):
            contrasts[a+' vs '+b] = {k:_difference({f:methods},a,b,k) for k in ('R','F','P')}
    return dict(methods=methods,token=_hash(token),missing=missing,effects=contrasts,
                route_receipt=routes['receipt'] if routes else None,
                partition=routes['partition']['receipt'] if routes else None,
                denominators=routes['partition']['denominators'] if routes else None,
                counts=routes['arms']['W']['counts'] if routes else None)


def _difference(rows,after,before,key):
    left,right = ([r[m].get(key) for r in rows.values()] for m in (before,after))
    return grid_plan.delta(left,right)


def _geometry(rows,other):
    delta = {k:_difference(rows,'W+E',other,k) for k in ENDPOINTS}
    gain = any(delta[k] is not None and delta[k]>0 for k in ('dice','R'))
    trigger = gain and delta['P'] is not None and delta['P']<0
    missing = [k for k in ENDPOINTS if delta[k] is None]
    if not trigger:
        status = 'unavailable' if delta['P'] is None or not gain and delta['R'] is None else 'absent'
    elif any(delta[k] is None for k in ROUTE_CHECKS):
        status = 'unavailable'
    elif any(delta[k]>=0 for k in ROUTE_CHECKS):
        status = 'geometry-dependent'
    elif any(delta[k] is None for k in ('middle_recovery','chord_recovery','chord_P')):
        status = 'pending-recovery'
    else:
        status = 'persistent'
    return dict(trigger=trigger,delta=delta,status=status,missing=missing)


def _alignment(rows):
    if all('shift_E' in r for r in rows.values()):
        result = grid_plan.discriminate(rows)
    else:
        effects = {k:_difference(rows,'W+E','W',k) for k in ('P','Q10','R','F')}
        losses = [k for k in ('P','Q10') if effects[k] is not None and effects[k]<0]
        result = dict(effects=effects,losses=losses,alignment={},actions=[])
    responses = {}
    for endpoint in REACH:
        gain = result['effects'][endpoint]
        if not result['losses'] or gain is None or gain<=0:
            continue
        contrast = result['alignment'].get(endpoint)
        if contrast is None:
            responses[endpoint] = 'unavailable'
        elif contrast['displaced_vs_W']<=0:
            responses[endpoint] = 'removed'
        elif contrast['aligned_vs_displaced']>0:
            responses[endpoint] = 'partial'
        else:
            responses[endpoint] = 'survived'
    return dict(result,responses=responses)


def eligibility(search,*,mechanism,native,reviews,controls=None,routes=None):
    """Compare all four private validation folds before releasing any intervention."""
    folds = _scope(search)
    required = {f'inner/{search}/{g}/{m}/0' for g in folds for m in METHODS}
    allowed = required | {f'inner/{search}/{g}/L/0' for g in folds}
    if (mechanism['search']!=search or mechanism['implementation']!=encoder.sha256(mechanisms.__file__)
            or not required<=set(native)<=allowed):
        raise ValueError('Foreign search or mechanism implementation')
    _complete(folds,mechanism['fields'])
    _complete(folds,reviews)
    if routes is not None:
        _complete(folds,routes)
    if controls is not None:
        if (controls['search']!=search or controls['source']!=digest(mechanism)
                or controls['implementation']!=encoder.sha256(control_maps.__file__)):
            raise ValueError('Unbound rolled encoder control')
        _complete(folds,controls['fields'])
    regions,coordinates,heads,fields,missing = {},{},{},{},{}
    actions = dict(G=[],N=[])
    pending = []
    pending_geometry = {}
    surviving = {k:[] for k in REACH}
    for g,ids in folds.items():
        fit = heads[g] = _fits(search,g,native)
        coordinates[g] = fit['W+E']['coordinates']
        values = fields[g] = {}
        for f in ids:
            values[f] = _field(search,g,f,mechanism['fields'][g][f],fit,native,reviews[g][f],
                               controls['fields'][g][f] if controls is not None else None,
                               routes[g][f] if routes is not None else None)
            if values[f]['missing']:
                missing[f] = values[f]['missing']
        rows = {f:r['methods'] for f,r in values.items()}
        alignment = _alignment(rows)
        geometry_checks = {'W+E vs '+m:_geometry(rows,m) for m in ('W','E')}
        causes = [k for k,v in geometry_checks.items() if v['status']=='persistent']
        awaiting = [k for k,v in geometry_checks.items() if v['status']=='pending-recovery']
        if awaiting:
            pending_geometry[g] = awaiting
        if 'unavailable' in alignment['responses'].values():
            pending.append(g)
        if causes or 'G' in alignment['actions']:
            actions['G'].append(g)
        if 'N' in alignment['actions']:
            actions['N'].append(g)
        for endpoint,status in alignment['responses'].items():
            if status in ('partial','survived'):
                surviving[endpoint].append(g)
        means = {m:{k:_mean(r[m][k] for r in rows.values()) for k in ('R','F','P','Q10')}
                 for m in METHODS}
        if controls is not None:
            for m in ('shift_E','roll_W','roll_E','roll_W+E'):
                means[m] = {k:_mean(r[m][k] for r in rows.values()) for k in ('R','F','P')}
        alignment['alignment_actions'] = alignment['actions']
        alignment['actions'] = [k for k,groups in actions.items() if g in groups]
        regions[g] = dict(fields=ids,means=means,geometry=geometry_checks,geometry_triggers=causes,
                          **alignment)
    recurring = {k:groups for k,groups in surviving.items() if len(groups)>=2}
    aggregate = {pair:{k:_mean(r['geometry'][pair]['delta'][k] for r in regions.values()) for k in ENDPOINTS}
                 for pair in ('W+E vs W','W+E vs E')}
    training = dict(N=dict(eligible=bool(recurring),endpoints=recurring,new_fits=len(folds) if recurring else 0,
                           parent='W+E',comparators=['W','W+E'],width=encoder.CHANNELS,
                           projection_seed=capacity_control.SEED))
    return _seal(search=search,folds=folds,coordinates=coordinates,heads=heads,fields=fields,regions=regions,
                 actions=actions,grid=actions['G'],expansion=actions['N'],surviving=surviving,
                 pending_displacement=pending,pending_geometry=pending_geometry,mean=aggregate,
                 refit_expansion=bool(recurring),training=training,missing=missing,
                 source=digest(mechanism),controls=digest(controls) if controls is not None else None,
                 offsets=list(grid_features.OFFSETS),core=encoder.CORE,token=grid_features.TOKEN,
                 grid_operator=encoder.sha256(grid_features.__file__),implementation=encoder.sha256(__file__))


def _committed(decision,g,jobs):
    encoders = set()
    for m in METHODS:
        job = jobs[m]
        fit = decision['heads'][g][m]
        row = json.loads(job['receipt'])
        if (job['state']!='committed' or job['key']!=fit['key'] or digest(row)!=fit['receipt']
                or row['threshold']!=fit['threshold'] or row['fitted_state_hash']!=fit['head']
                or digest(row['training_coordinates'])!=decision['coordinates'][g]
                or row['runtime_digest']!=fit['runtime']):
            raise ValueError('Changed prediction job or fitted head')
        if 'E' in m:
            encoders.add(digest(row['encoder_identity']))
            if (row['encoder_identity']['recipe']!=encoder.RECIPE
                    or any(row['feature_cache_hashes'][f]!=decision['fields'][g][f]['token']
                           for f in decision['folds'][g])):
                raise ValueError('Changed encoder grid')
    if len(encoders)!=1:
        raise ValueError('The two encoder branches used different encoders')


def _grid_field(decision,g,f,item,jobs,tokens,partition,seam):
    _verify(partition)
    original = decision['fields'][g][f]
    if (partition['field']!=f or partition['seam']!=seam or item['route_ids']!=partition['ids']
            or item['route_seam']!=partition['route_seam'] or original['partition'] is not None
            and partition['receipt']!=original['partition']):
        raise ValueError('Changed reference routes or seam partition')
    if (set(tokens)!={str(k) for k in (0,*grid_features.OFFSETS)}
            or len({_hash(h) for h in tokens.values()})!=len(tokens) or tokens['0']!=original['token']
            or set(item['heads'])!=set(METHODS)):
        raise ValueError('Incorrect encoder token grids or heads')
    expected = {m:original['methods'][m] for m in METHODS}
    # Prospective observations pin each raw plane. The historical grid
    # evaluator identifies the checked split archive containing that plane.
    if any('score_hashes' in jobs[m] for m in METHODS):
        for m in METHODS:
            hashes = jobs[m].get('score_hashes',{})
            if set(hashes) != set(decision['folds'][g]) or hashes[f] != expected[m]['score']:
                raise ValueError('Original field differs from the checked prediction archive')
            expected[m] = dict(expected[m], score=_hash(jobs[m]['artifact_hash']))
    grid_evaluation.check_field(item,f,jobs,expected,tokens)
    for name,row in item['scores'].items():
        if (name in expected and expected[name]['choices'] is not None
                and digest(row['choices'])!=expected[name]['choices']):
            raise ValueError('Different original route choices')
        for part in PARTS:
            actual = row[part]
            if any(actual[k]!=v for k,v in partition['denominators'][part].items()):
                raise ValueError('Changed pixel, route or site denominators')
            for k,denominator in [('R','skeleton'),('F','sites'),('P','routes')]:
                if (_rate(actual[k]) is None)!=(actual[denominator]==0):
                    raise ValueError('Undefined measurements require an empty stratum')
    return dict(grid=digest(item),partition=partition['receipt'],tokens=tokens,
                counts=partition['denominators'])


def follow_up(decision,*,fields,tokens,partitions,jobs):
    """Release frozen averaging or overlap only from complete, independently bound grid diagnostics."""
    _verify(decision)
    search = decision['search']
    folds = _scope(search)
    if (not decision['grid'] or decision['folds']!=folds or set(jobs)!=set(folds)
            or decision['implementation']!=encoder.sha256(__file__)
            or decision['grid_operator']!=encoder.sha256(grid_features.__file__)
            or decision['offsets']!=list(grid_features.OFFSETS)):
        raise ValueError('No matching frozen grid authorization')
    for source in (fields,tokens,partitions):
        _complete(folds,source)
    seam = digest_bytes(grid_features.seam_mask(tuple(MANIFEST['shape_yx'])).tobytes())
    inputs = {}
    for g,ids in folds.items():
        _committed(decision,g,jobs[g])
        inputs[g] = {f:_grid_field(decision,g,f,fields[g][f],jobs[g],tokens[g][f],partitions[g][f],seam)
                     for f in ids}
    result = grid_evaluation.summarize(fields,search)
    missing = {}
    for g,row in result['regions'].items():
        for f,item in fields[g].items():
            inputs[g][f]['effects'] = {k:grid_evaluation.pairing({f:item},*k.split(' vs '))
                                       for k in row['comparisons']}
            inputs[g][f]['missing'] = [f'{name}.{part}.{metric}' for name,arm in item['scores'].items()
                                       for part in PARTS for metric,value in arm[part].items() if value is None]
        absent = {k:[part for part in PARTS if v[part]['P'] is None] for k,v in row['comparisons'].items()}
        if any(absent.values()):
            missing[g] = {k:v for k,v in absent.items() if v}
    first = next(iter(result['regions'].values()))['comparisons']
    aggregate = {k:{part:{metric:_mean(r['comparisons'][k][part][metric] for r in result['regions'].values())
                          for metric in values} for part,values in parts.items()} for k,parts in first.items()}
    return _seal(search=search,source=decision['receipt'],inputs=inputs,folds=folds,
                 regions=result['regions'],actions=result['actions'],missing=missing,mean=aggregate,
                 questions={k:v for k,v in result['actions'].items() if v},
                 parent='W+E',comparators=['W+E','W'],new_fits=0,
                 offset=grid_features.OFFSETS[0],stride=encoder.CORE//2,
                 parent_heads={g:r['W+E']['head'] for g,r in decision['heads'].items()},
                 implementation=encoder.sha256(__file__))
