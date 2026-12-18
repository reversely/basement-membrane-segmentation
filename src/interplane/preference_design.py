"""Admission for a rank-only comparison. The earlier audit authorized inputs alone."""
from pathlib import Path

from nomad_harness import data
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, digest, read, source, slug
from . import (boundary, denominator_study, evidence_design, route_coefficients as model,
               route_denominators as gate, route_features, route_provenance, route_review)

BRANCH = 'preference'
OPERATOR = 'route-preference'
PRIMARY = 'native'
CONTROLS = ('contrast','shuffled')
PROFILE = 'native-flank-boundaries'
FITS = len(data.GROUPS)*len(model.ARMS)


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    _,_,prior = denominator_study.specification(PROGRAMS/denominator_study.OPERATOR)
    if (plan['id']!=folder.name or policy['kind']!=evidence_design.KIND
            or plan['seeds']!=[route_provenance.TRIAL,prior['trial'],PROFILE]
            or policy['prerequisite_cycles']!=[route_review.KIND]
            or branch!=BRANCH or spec['operator']!=OPERATOR or spec['primary']!=PRIMARY
            or spec['controls']!=list(CONTROLS) or spec['area']!='representation'
            or spec['settings']!=dict(repetitions=route_features.REPS,profile_nm=route_features.RADIUS_NM,
                sigma_nm=route_features.SMOOTH_NM,arm='nonnegative-unit-margin',target='unequal',
                forecast_factor=1.5,max_memory_gib=2)
            or any(spec[k]!=prior[k] for k in ('source_review','source_decision','evidence'))
            or Path(spec['evidence']).name!=spec['evidence'] or spec['limits']['max_fits']!=FITS
            or plan['limits']['additional_fits']!=FITS):
        raise ValueError('Require a new decision on the complete registered local preference contrast')
    return plan,branch,spec


def partitions(proof):
    fields = data.MARKED
    def fingerprints(f):
        return {fields[f][k]['sha256_uint8_c_order'] for k in ('image','drawing')}
    for g in data.GROUPS:
        ids = proof['folds'][g]
        if (sorted(ids['train'])!=model.sources(g)
                or sorted(ids['test'])!=sorted(f for f in fields if fields[f]['group']==g)
                or set.union(*(fingerprints(f) for f in ids['train'])) &
                   set.union(*(fingerprints(f) for f in ids['test']))):
            raise ValueError('Training and held acquisitions must be distinct by group and content')
    return {g:{k:sorted(entries[k]) for k in ('train','test')} for g,entries in proof['folds'].items()}


def question(folder):
    plan,branch,spec = specification(folder)
    original,denominators,profile = plan['seeds']
    base = denominator_study.question(PROGRAMS/denominator_study.OPERATOR)
    reg,result = evidence_design.parent(denominators)
    counts = denominator_study.validate(result)
    native,outcomes = evidence_design.parent(profile)
    if (reg['design']!=denominator_study.authorized(PROGRAMS/denominator_study.OPERATOR)
            or counts['trial']!=original or counts['barrier']!=base['barrier']
            or counts['assessment']!=spec['source_decision'] or counts['replay']!=base['replay']
            or native['sources']['boundary.py']!=source(boundary.__file__)
            or outcomes['seal']!=digest(outcomes['predictions']) or not outcomes['common']
            or not set(data.MARKED).issubset(outcomes['outcomes'])
            or set(outcomes['outcomes'])!=set(native['inputs']['fields'])):
        raise ValueError('Different counts, sealed image assessment or pre-reveal library')
    phases = partitions(gate._public()['proof'])
    # Time the most heavily marked acquisition in the first exclusion's training set.
    # The forecast determines whether the entire comparison can proceed, never its arms.
    first = max(phases[data.GROUPS[0]]['train'],key=lambda f:data.MARKED[f]['drawing']['painted_pixels'])
    return dict(base,name=slug(spec['trial']),branch=branch,eligible=base['eligible'] and counts['eligible'],
                plan=digest(plan),protocol=source(folder/'protocol.md'),partitions=phases,
                denominators=dict(trial=denominators,registration=digest(reg),result=digest(result),
                                  receipt=counts['receipt'],missing=counts['missing'],groups=counts['groups']),
                native=dict(trial=profile,registration=digest(native),result=digest(outcomes),
                            source=source(boundary.__file__),common=outcomes['common'],total=outcomes['total']),
                first=first,settings=spec['settings'],fits=FITS)


def authorized(folder):
    plan,branch,spec = specification(folder)
    screen = read(folder/branch/'screening.json')
    approval = read(folder/branch/'assignment.json')
    q = question(folder)
    evidence_design.validate(approval['review'])
    if (not q['eligible'] or q!=screen['question'] or approval['screening']!=digest(screen)
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise PermissionError('Blinded counts and an independent preference decision must precede fitting')
    return dict(operator=OPERATOR,cycle=plan['id'],branch=branch,assignment=digest(approval),
                screening=digest(screen),area=spec['area'],proposal=q['name'],primary=PRIMARY,
                controls=list(CONTROLS),arms=[PRIMARY,*CONTROLS],grids=list(GRIDS),limits=spec['limits'],
                **{k:q[k] for k in ('source_trial','panel','outcome','barrier','review','original','authority',
                   'replay','study','search','seed_offset','first','settings','fits','denominators','native')})
