"""Admission for a balanced depth comparison, with an independent training-only cost trial."""
from math import ceil, isfinite
from statistics import mean

from nomad_harness import fixed_board
from nomad_harness.cycle_records import checked_result
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source

from . import evidence_design, paired_assessment, paired_heads, paired_scoring


KIND = 'depth-pairing'
MAPS = evidence_design.MAPS


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    spec, pilot = policy['experiments']['pairing'],policy['pilot']
    fits = spec['pairs']*len(GROUPS)*len(paired_scoring.SINGLES)
    if (folder.name!=plan['id'] or policy['kind']!=KIND or spec['operator']!=KIND
            or spec['pairs']!=len(paired_assessment.PAIRS) or spec['recurrence']!=3
            or spec['primary']!=paired_assessment.PRIMARY or spec['limits']['max_fits']!=fits
            or plan['limits']['additional_fits']!=fits or spec['planning_margin']<1
            or pilot['operator']!='pairing-pilot' or pilot['limits']['max_fits']!=0
            or spec['trial']==pilot['trial'] or '/' in spec['evidence'] or '\\' in spec['evidence']):
        raise ValueError('Invalid paired schedule plan')
    return plan,spec,pilot


def trigger(folder):
    plan,spec,_ = specification(folder)
    name, = plan['seeds']
    reg,r = evidence_design.parent(name)
    d = reg['design']
    pairing = paired_scoring.scheme(reg)
    m,f = d['baseline'],d['alternate']
    rivals = [m,f,*[k for k in d['arms'] if k!='late']]
    if (d['search']!='all' or d['seed_offset'] or r.get('unresolved')
            or set(r['fields'])!=set(MARKED) or set(reg['inputs'])!=set(GROUPS)
            or d['primary']!='split' or set(d['arms'])!={'split','early','reversed','late'}):
        raise ValueError('Incomplete or different motivating depth release')
    _,parent = evidence_design.parent(d['source_trial'])
    if digest(parent)!=reg['outcome']:
        raise ValueError('Different single-depth training release')
    shared = ('seed','activation','initialization','permutations','iterations','inputs','weights',
              'train_fields','validation_fields','coordinate_digest','revision','source')
    steps,prior = 0,{}
    for group,fold in reg['inputs'].items():
        a,b = (parent['fits'][group][k] for k in (m,f))
        if (any(a[k]!=b[k] for k in shared) or not a['weights'] or a['seed']!=reg['recipe']['seed']
                or any(a['training_hashes'][k]!=b['training_hashes'][k] for k in ('y','mass','lengths'))
                or a['train_fields']!=fold['train'] or a['validation_fields']!=fold['test']
                or fold['test']!=sorted(k for k,v in MARKED.items() if v['group']==group)
                or fold['train']!=sorted(set(MARKED)-set(fold['test']))):
            raise ValueError('The two motivating heads do not form a matched pair')
        steps += a['iterations']
        prior[group] = {k:sum(fit['usage'][k] for fit in (a,b)) for k in ('wall_seconds','cpu_seconds')}
    grids = {}
    common = set(GROUPS)
    for grid in GRIDS:
        late = key('late',grid)
        stats = {k:fixed_board.paired(r['fields'],late,key(k,grid)) for k in rivals}
        for field,row in r['fields'].items():
            if any(row['metrics'][key(k,grid)]['whole']!=parent['fields'][field]['metrics'][key(k,grid)]['whole']
                   for k in (m,f)):
                raise ValueError('A control drawing or score changed')
        delta = {k:s['delta']['dice'] for k,s in stats.items()}
        regions = {}
        for g in GROUPS:
            fields = reg['inputs'][g]['test']
            regions[g] = dict(m=stats[m]['regions'][g]['delta']['dice'],
                              f=stats[f]['regions'][g]['delta']['dice'],
                              omission_nm=mean(r['fields'][i]['extra'][late]-r['fields'][i]['extra'][key(m,grid)]
                                               for i in fields))
        common.intersection_update(g for g,v in regions.items() if min(v['m'],v['f'])>0)
        grids[grid] = dict(late=stats[m]['candidate'],delta=delta,regions=regions)
    eligible = all(min(v['delta'].values())>0 for v in grids.values()) and len(common)>=spec['recurrence']
    schedules = {p:dict(a=a,b=b) for p,(a,b) in zip(paired_assessment.PAIRS,
                     paired_heads.seeds(spec['namespace'],reg,plan['policy'],spec['pairs']),strict=True)}
    return dict(eligible=eligible,source_trial=name,registration=digest(reg),result=digest(r),
                controls=[m,f],paired=pairing,grids=grids,common=sorted(common),required=spec['recurrence'],
                schedules=schedules,training_fields=sum(len(x['train']) for x in reg['inputs'].values()),
                original_usage=prior,steps=steps*len(paired_scoring.SINGLES)*spec['pairs'],
                evidence=source(MAPS/spec['evidence']),protocol=source(folder/'protocol.md'),plan=digest(plan))


def forecast(spec,trigger,measurement,assessment,verification):
    """Scale measured phases by actual work units, retaining the assumptions with the result."""
    m,a = measurement,assessment
    if (m['role']!='training' or a['role']!='training' or m['fold']!=GROUPS[0]
            or m['field']!=a['field'] or a['prediction']!=m['receipt']
            or m['registration']!=trigger['registration'] or m['fold']!=a['fold']
            or verification['schedules']!=trigger['schedules']
            or any(x['receipt']!=digest({k:v for k,v in x.items() if k!='receipt'}) for x in (m,a,verification))):
        raise ValueError('Cost evidence is not bound to the training-only rehearsal')
    timing,storage = m['timing'],m['storage']
    units = timing['units']
    pairs = spec['pairs']
    jobs = len(GROUPS)*pairs
    views = len(paired_scoring.ARMS)*len(GRIDS)
    planes = len(MARKED)*pairs*views
    heads = len(paired_scoring.SINGLES)
    if (units['training_fields']!=len(m['training_features']) or units['single_head_fields']!=2*units['training_fields']
            or units['reference_arm_grids']!=units['calibrated_arm_grids']
            or units['sealed_planes']!=storage['plane_count'] or storage['npy_bytes']!=a['sizes']['maps']
            or storage['proposal_bytes']!=a['sizes']['proposals']):
        raise ValueError('Inconsistent counts for the pilot products')
    # Projection includes the held images but only the four constituent heads.
    projection = (trigger['training_fields']+len(MARKED))*pairs*heads/units['single_head_fields']
    # Time for sorting and matching scales with the number of training pixels.
    calibration = pairs*trigger['training_fields']/units['training_fields']*views/units['calibrated_arm_grids']
    seal = planes/units['sealed_planes']
    parts = {}
    for unit in ('cpu_seconds','wall_seconds'):
        parts[unit] = dict(fit=sum(v[unit] for v in trigger['original_usage'].values())*2*pairs,
                verification=verification[unit]*2*pairs*2,projection=timing['projection'][unit]*projection,
                calibration=timing['calibration'][unit]*calibration,
                sealing=timing['sealing'][unit]*seal,assessment=a[unit]*seal)
    # Account for the ledger and published records as well as the native score files.
    sizes = a['sizes']
    parts['bytes'] = dict(maps=ceil(sizes['maps']*seal),proposals=ceil(sizes['proposals']*seal),
            details=ceil(sizes['details']*seal),states=verification['state_bytes']*2*pairs,
            records=ceil((sizes['measurement']+sizes['prediction'])*seal*3
                         +verification['record_bytes']*2*pairs*3))
    if any(v<0 or not isfinite(v) for row in parts.values() for v in row.values()):
        raise ValueError('Invalid timing or storage in rehearsal')
    limits = spec['limits']
    cap = dict(cpu_seconds=limits['max_cpu_hours']*3600,wall_seconds=limits['max_seconds'],
               bytes=limits['max_gb']*10**9)
    estimates = {k:sum(row.values()) for k,row in parts.items()}
    request = {k:ceil(v*spec['planning_margin']) for k,v in estimates.items()}
    return dict(parts=parts,estimates=estimates,margin=spec['planning_margin'],request=request,caps=cap,
                fits=jobs*heads,training_cutoffs=jobs*views,held_planes=planes,
                eligible=all(request[k]<=v for k,v in cap.items()))


def screening(folder,q):
    _,spec,pilot = specification(folder)
    name = pilot['trial']
    reg = read(PUBLIC/name/'registration.json')
    release = checked_result(name,digest(reg))
    if (reg['design']!=design(folder,True,q) or source(PUBLIC/name/'protocol.md')!=reg['protocol']
            or not release or reg['schedules']!=q['schedules']):
        raise ValueError('Incomplete or different training pilot')
    r = release['results']
    budget = forecast(spec,q,r['measurement'],r['assessment'],r['verification'])
    if budget!=r['forecast']:
        raise ValueError('Changed cost forecast')
    return dict(trigger=q,pilot=dict(trial=name,registration=digest(reg),result=release['result_digest']),
                forecast=budget,eligible=q['eligible'] and budget['eligible'])


def design(folder,pilot,q=None):
    plan,spec,pre = specification(folder)
    q = trigger(folder) if q is None else q
    checkpoint = read(folder/'trigger.json')
    if not q['eligible'] or q!=checkpoint['trigger']:
        raise ValueError('The late average must beat all five competitors and recur across both grids')
    job = pre if pilot else spec
    d = dict(operator=job['operator'],cycle=plan['id'],branch='pairing',area=spec['area'],
             proposal=slug(job['trial']),study=read(PUBLIC/q['source_trial']/'design.json')['study'],
             source_trial=q['source_trial'],trigger=digest(checkpoint),search='all',seed_offset=0,
             primary='training' if pilot else spec['primary'],limits=job['limits'],
             arms=['m','f','late'] if pilot else list(paired_scoring.ARMS))
    if not pilot:
        branch = folder/'pairing'
        screen = read(branch/'screening.json')
        decision = read(branch/'assignment.json')
        if (screen['question']!=screening(folder,q) or not screen['question']['eligible']
                or decision['screening']!=digest(screen) or decision['response_digest']!=digest(decision['review'])
                or decision['review']['action']!='compare'):
            raise ValueError('No binding investigator admission for the pairing')
        evidence_design.validate(decision['review'])
        d.update(assignment=digest(decision),pilot=screen['question']['pilot'])
    return d
