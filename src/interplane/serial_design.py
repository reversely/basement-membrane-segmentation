"""Score gate for transfer of a complete, paired five-region readout comparison."""
from nomad_harness.cycle_records import checked_result
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source

from . import serial, serial_evaluation as scoring
from .serial_trial import KIND


def question(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    spec = policy['experiments']['recognition']
    blocks = policy['blocks']
    grids = policy['grids']
    limits = policy['trial_limits']
    if (plan['id']!=folder.name or policy['kind']!=KIND or policy['scope']!='single-serial-face'
            or blocks!=list(serial.BLOCKS) or grids!=list(serial.GRIDS) or limits['max_fits']!=0
            or set(policy['heads'])!={str(b) for b in blocks} or len(plan['seeds'])!=1
            or spec['primary']!=scoring.variant(blocks[0],grids[1])
            or any(type(policy[k])!=int or policy[k]<1 for k in ('view_batch','report_views'))):
        raise ValueError('Unregistered readout, sampling grid or fit cost')
    seed = slug(plan['seeds'][0])
    registration = read(PUBLIC/seed/'registration.json')
    trial = checked_result(seed,digest(registration))
    if not trial:
        raise ValueError('The frozen comparison has not released')
    d, scores = registration['design'], trial['results']
    middle, final = (policy['heads'][str(b)] for b in blocks)
    ref = scores['reference']
    later = grids[1]+'-'+final
    if (d['primary']!=middle or scores['candidate']!=grids[1]+'-'+middle
            or final not in d['arms'] or middle.split('-').count('depth')!=1
            or [k for k in middle.split('-') if k!='depth']!=final.split('-')
            or later not in scores['control'] or set(registration['inputs'])!=set(GROUPS)
            or any(set(row['test'])!={f for f,a in MARKED.items() if a['group']==g}
                   for g,row in registration['inputs'].items())):
        raise ValueError('Source must differ only by the chosen encoder readout')
    controls = {name:scores['comparisons'][name]['estimate'] for name in (ref,later)}
    baseline, = (item for item in read(PUBLIC.parent/'microscopy-join.json').values()
                 if isinstance(item,dict) and item.get('batch')==policy['baseline_batch'])
    held, = [k for k in baseline['masks'] if k.isdecimal()]
    eligible = scores['prediction_met'] and all(r['delta']['dice']>0 for r in controls.values())
    return dict(name=slug(spec['trial']), source_trial=seed, parent=digest(registration),
                origin=trial['result_digest'], eligible=eligible, heads=policy['heads'],
                archive=ref, counterpart=later, candidate=scores['candidate'],
                evidence={k:{f:r[f] for f in ('parent','candidate','delta','relative','regions')}
                          for k,r in controls.items()},
                batch=baseline['batch'], held=held, serial_baseline=baseline['masks'][held],
                policy=digest(plan), protocol=source(folder/'protocol.md'),
                literature=source(PUBLIC.parent/'maps/interplane-literature.md'),
                method=source(PUBLIC.parent.parent/'INTERPLANE.md'))


def validate(review):
    if (review['action'] not in ('compare','defer') or any(not v.strip() for v in review.values())
            or review['action']=='compare' and review['fit']!='exact'):
        raise ValueError('A matched, explicitly falsifiable comparison is required')


def authorized(folder):
    root = folder/'recognition'
    screen, item = read(root/'screening.json'), read(root/'assignment.json')
    q = question(folder)
    validate(item['review'])
    if (not q['eligible'] or screen['question']!=q or item['screening']!=digest(screen)
            or item['response_digest']!=digest(item['review']) or item['review']['action']!='compare'):
        raise ValueError('No valid score-triggered authorization')
    policy = read(folder/'plan.json')['policy']
    spec = policy['experiments']['recognition']
    return dict(operator=KIND, cycle=folder.name, area=spec['area'], proposal=q['name'],
                source_trial=q['source_trial'], origin=q['origin'], assignment=digest(item),
                search='serial', seed_offset=read(PUBLIC/q['source_trial']/'design.json')['seed_offset'],
                held=q['held'], batch=q['batch'], serial_baseline=q['serial_baseline'], heads=q['heads'],
                limits=policy['trial_limits'], blocks=policy['blocks'], grids=policy['grids'],
                arms=[scoring.variant(b,g) for b in policy['blocks'] for g in policy['grids']],
                primary=spec['primary'], view_batch=policy['view_batch'], report_views=policy['report_views'])
