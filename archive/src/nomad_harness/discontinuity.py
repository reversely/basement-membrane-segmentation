"""Measure the two registered joins on frozen, paired validation logits and clean images."""
from pathlib import Path
from statistics import mean

import numpy as np

from .data import GROUPS, MANIFEST, MARKED, _read_array
from .encoder import RECIPE, sha256
from .grid_features import TOKEN
from .map_evidence import classify_signs
from .valency import digest


SOURCES = ('parent','overlap','clean')
AXES = ('y','x')


def geometry(recipe, stride, shape):
    core = recipe['core']
    if (recipe != RECIPE or stride*2 != core or stride%TOKEN or core//TOKEN <= 2
            or len(shape)!=2 or min(shape)<2*core):
        raise ValueError('Unexpected tiling or no complete interior period')
    return dict(core=core, stride=stride, token=TOKEN, phases=list(range(0,core,TOKEN)),
                shape=list(shape), periods=[n//core-1 for n in shape])


def archive(root, identity):
    if len(identity)!=64 or any(c not in '0123456789abcdef' for c in identity):
        raise ValueError('Invalid prediction digest')
    path = root/'objects'/(identity+'.npz')
    if sha256(path)!=identity:
        raise ValueError('Changed prediction archive')
    return path


def inputs(root, config, design, comparison, receipts):
    """Pin the complete field set and its existing heads before any new measurement."""
    plan = comparison['plan']
    search, parent = plan['search'],plan['parent']
    groups = set(GROUPS)-{search}
    by_group = {g:sorted(k for k,v in MARKED.items() if v['group']==g) for g in sorted(groups)}
    if (config.get('scope')!='development' or search not in GROUPS or comparison['action']!='overlap'
            or parent not in ('E','W+E') or plan['folds']!=by_group
            or set(comparison['fields'])!=groups or set(comparison['calibration'])!=groups
            or design['arms']!=list(SOURCES[:2]) or design['control']!=SOURCES[2]
            or design['resources']!=dict(fits=0,new_predictions=0,drawing_reads=0,encoder_passes=0)):
        raise ValueError('Requires a complete saved development overlap comparison')
    grid = geometry(config['encoder_identity']['recipe'],plan['stride'],MANIFEST['shape_yx'])
    fields = {}
    for group, expected in by_group.items():
        output = comparison['calibration'][group]
        rows = comparison['fields'][group]
        key = '/'.join(('inner',search,group,parent,str(design['seed_offset'])))
        receipt = receipts[key]
        train = sorted(f for f,v in MARKED.items() if v['group'] in groups-{group})
        if (sorted(rows)!=expected or sorted(output['fields'])!=expected
                or sorted(receipt['fields'])!=expected or sorted(receipt['train_fields'])!=train
                or sorted(output['training'])!=train or output['parent']!=key
                or output['fold']!=group or output['search']!=search or output['action']!='overlap'
                or receipt['fold']!=group or receipt['method']!=parent
                or receipt['seed_offset']!=design['seed_offset'] or output['plan']!=digest(plan)
                or output['head']!=plan['parent_heads'][group] or output['head']!=receipt['fitted_state_hash']):
            raise ValueError('Different trained state or fold for '+group)
        for field in expected:
            record = rows[field]
            before = record['parents'][parent]
            after = output['fields'][field]
            if (before['job']!=key or before['threshold']!=receipt['threshold']
                    or record['field']!=field or record['inputs']!=digest(output)
                    or after['shape']!=grid['shape'] or after['dtype']!='float32'):
                raise ValueError('Unmatched score source for '+field)
            fields[field] = dict(group=group, head=output['head'], training=receipt['coordinate_digest'],
                                 parent=before['artifact'], overlap=after['artifact'], values=after['score_bytes'],
                                 clean=MARKED[field]['image']['sha256_uint8_c_order'])
    for identity in sorted({v[k] for v in fields.values() for k in SOURCES[:2]}):
        archive(root,identity)
    return dict(grid=grid,fields=fields,search=search,parent=parent)


def profile(array, grid, axis):
    """Absolute adjacent differences on whole lines. Phase zero is the first pixel after a join."""
    if list(array.shape)!=grid['shape']:
        raise ValueError('Mismatched grid dimensions')
    normal = np.moveaxis(array,axis,0)
    start = np.arange(1,grid['periods'][axis]+1)*grid['core']
    lines = start[:,None]+np.asarray(grid['phases'])[None,:]
    jumps = normal[lines].astype(np.float64)-normal[lines-1].astype(np.float64)
    return np.abs(jumps).mean(axis=(0,2),dtype=np.float64).tolist()


def measure(root, config, spec, grid, field, siblings):
    from .ledger import digest_bytes
    image = _read_array(Path(config['data_root']),MARKED[field]['image'],tuple(grid['shape']))
    if digest_bytes(image.tobytes()) != spec['clean']:
        raise ValueError('Unexpected clean image')
    channels = {'clean':image}
    for key in SOURCES[:2]:
        with np.load(archive(root,spec[key]),allow_pickle=False) as data:
            if sorted(data.files)!=(siblings if key=='parent' else [field]):
                raise ValueError('Prediction archive does not match its validation fold')
            score = data[field]
        if score.dtype!=np.float32 or not np.isfinite(score).all():
            raise ValueError('Invalid saved logits')
        if key=='overlap' and digest_bytes(score.tobytes())!=spec['values']:
            raise ValueError('Changed overlap logits')
        channels[key] = score
    return {axis:{k:profile(channels[k],grid,i) for k in SOURCES} for i,axis in enumerate(AXES)}


def average(profiles):
    rows = list(profiles)
    return {k:[mean(column) for column in zip(*(p[k] for p in rows),strict=True)] for k in SOURCES}


def contrast(profiles, grid):
    old, added = [grid['phases'].index(i) for i in (0,grid['stride'])]
    def excess(row):
        reference = mean(x for i,x in enumerate(row) if i not in (old,added))
        a,b = row[old]-reference,row[added]-reference
        return dict(reference=reference,old=a,added=b,total=a+b)
    result = {k:excess(profiles[k]) for k in SOURCES}
    parent, changed = result['parent'],result['overlap']
    d = {k:changed[k]-parent[k] for k in ('old','added','total')}
    if parent['old']<=0:
        decision = 'no parent excess'
    elif d['old']>=0:
        decision = 'no relief'
    elif d['added']>0 and changed['added']>0:
        decision = 'fully offset' if d['total']>=0 else 'partly redistributed'
    else:
        decision = 'smoother joins'
    return dict(result,delta=d,decision=decision,removed=-d['total']/parent['total'] if parent['total']>0 else None)


def summarize(plan, measured, comparison):
    grid, manifest = plan['grid'],plan['fields']
    if set(measured)!=manifest.keys() or any(set(v)!=set(AXES) for v in measured.values()):
        raise ValueError('Missing paired field or axis')
    for axes in measured.values():
        for row in axes.values():
            if set(row)!=set(SOURCES) or any(len(p)!=len(grid['phases']) or not np.isfinite(p).all()
                                            for p in row.values()):
                raise ValueError('Incomplete phase profile')
    by_field = {f:average(axes.values()) for f,axes in measured.items()}
    by_region = {g:average(by_field[f] for f in fields) for g,fields in comparison['plan']['folds'].items()}
    regions = {g:contrast(v,grid) for g,v in by_region.items()}
    effects = comparison['summary']['comparisons'][plan['parent']]
    for g,row in regions.items():
        row['performance'] = effects['zones']['regions'][g]
    def directions(key):
        signs = classify_signs({g:v['delta'][key] for g,v in regions.items()})
        return dict(increased=signs['support'],decreased=signs['contradiction'],tied=signs['tie'],
                    unavailable=signs['unavailable'],
                    pattern=signs['result'].replace('support','increase').replace('contradiction','decrease'))
    return dict(profiles=measured, fields={f:contrast(v,grid) for f,v in by_field.items()},
                regions=regions, mean=contrast(average(by_region.values()),grid),
                changes={k:directions(k) for k in ('old','added','total')},
                axes={axis:contrast(average(average(measured[f][axis] for f in fields)
                                     for fields in comparison['plan']['folds'].values()),grid) for axis in AXES},
                lines_per_phase={axis:grid['periods'][i] for i,axis in enumerate(AXES)},
                pairs_per_phase={axis:grid['periods'][i]*grid['shape'][1-i] for i,axis in enumerate(AXES)},
                performance=effects['zones']['mean'])
