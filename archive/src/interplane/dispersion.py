"""A conservative feasibility bound for difficulty-matched weight allocation.

Every moved weight must come from a row at most one logit interval away.
Allow every row to choose its own most extreme source independently. This
overestimates feasible motion because no common bins or one-to-one pairing
are required. The triangle inequality bounds the change in core mass
concentration for *any* assignment, including every randomized partition.
"""
from fractions import Fraction
from statistics import mean

import numpy as np
from threadpoolctl import threadpool_limits

from nomad_harness import encoder, frontier_weights as weights
from nomad_harness.data import GROUPS, MANIFEST
from nomad_harness.trial_control import digest


def bounds(logits, mass, core, width):
    if (logits.ndim!=1 or not len(logits) or logits.shape!=mass.shape or mass.shape!=core.shape
            or not np.isfinite(logits).all() or not np.isfinite(mass).all() or (mass<0).any()
            or not np.isfinite(width) or width<=0 or core.dtype.kind not in 'iu' or (core<0).any()):
        raise ValueError('Need aligned training scores, nonnegative row weights, cores and a finite interval')
    n = len(mass)
    # The frozen teacher uses (2 * average_rank - 1) / n. Work in the
    # corresponding integer units so concentration and the inequality are exact.
    scale = np.rint(mass*n).astype(np.int64)
    if not np.array_equal(scale/n,mass) or sum(map(int,scale))!=n*n:
        raise ValueError('Unverified rank-weight scale')
    order = np.argsort(logits,kind='stable')
    x,w = logits[order].astype(np.float64),scale[order]
    if (np.diff(w)<0).any() or ((np.diff(x)==0)&(np.diff(w)!=0)).any():
        raise ValueError('Mass must be nondecreasing and tied at equal teacher scores')
    # Outward rounding deliberately retains a borderline pair even if
    # it would be separated by the registered mathematical interval.
    reach = np.nextafter(float(width),np.inf)
    lo = np.searchsorted(x,np.nextafter(x-reach,-np.inf),side='left')
    hi = np.searchsorted(x,np.nextafter(x+reach,np.inf),side='right')-1
    movement = np.maximum(w-w[lo],w[hi]-w)
    deviations = {}
    for k,m in zip(core,scale,strict=True):
        k = int(k)
        deviations[k] = deviations.get(k,0)+int(m)-n
    return dict(n=n,denominator=2*n*n,observed=sum(abs(k) for k in deviations.values()),
                bound=sum(map(int,movement)),singletons=int((lo==hi).sum()),
                movable=int((movement>0).sum()),cores=len(deviations))


def inspect(data,g,release,width):
    with threadpool_limits(limits=2,user_api='blas'):
        teacher,prior,source = weights._sources(data,g)
        assignment = release['assignments'][g]
        if (assignment['source']!=source or assignment['coordinate_digest']!=prior['coordinate_digest']
                or assignment['weights']['parent']!=prior['weights']
                or assignment['core_px']!=encoder.CORE or assignment['train_fields']!=prior['train_fields']):
            raise ValueError('The dispersion question must use the released teacher and coordinates')
        records = {}
        for f in prior['train_fields']:
            parent,proof = weights._field(data,g,f,teacher,prior)
            if proof!=assignment['fields'][f]:
                raise ValueError('Could not reproduce the verified local ranking for '+f)
            directory,_ = data.model.inputs[g,f]
            with np.load(directory/'rows.npz',allow_pickle=False) as rows:
                unmarked = ~rows['labels']
                pixels = rows['indices'][unmarked]
                logits = teacher.head.decision_function(teacher.scaler.transform(rows['original']))[unmarked]
            mass = parent[weights.BASELINE][unmarked]
            if (weights._hash(logits)!=proof['logits'] or mass.size!=proof['unmarked']
                    or float(np.average(logits,weights=mass))!=proof['weighted_mean_logit']['parent']):
                raise ValueError('Changed teacher difficulty in '+f)
            shape = tuple(MANIFEST['shape_yx'])
            y,x = np.unravel_index(pixels,shape)
            core = (y//encoder.CORE)*((shape[1]+encoder.CORE-1)//encoder.CORE)+x//encoder.CORE
            record = bounds(logits,mass,core,width)
            if record['observed']/record['denominator']!=proof['concentration']['parent']:
                raise ValueError('Did not reproduce the original core concentration in '+f)
            records[f] = dict(record,source=digest(proof),logits=proof['logits'],
                              weights=proof['weights']['parent'])
    return dict(fold=g,fields=records,teacher=source['teacher_state'],assignment=digest(assignment))


def summarize(records,release,settings):
    required = Fraction(str(settings['minimum_reduction']))
    if not 0<required<=1 or set(records)!=set(GROUPS):
        raise ValueError('Require an admissible reduction and all five training folds')
    reports = {}
    for g,raw in records.items():
        assignment = release['assignments'][g]
        fields = raw['fields']
        if (raw['fold']!=g or raw['teacher']!=assignment['source']['teacher_state']
                or raw['assignment']!=digest(assignment) or set(fields)!=set(assignment['fields'])):
            raise ValueError('Incomplete fold or mismatched source')
        for f,row in fields.items():
            proof = assignment['fields'][f]
            if (row['source']!=digest(proof) or row['logits']!=proof['logits']
                    or row['weights']!=proof['weights']['parent'] or row['n']!=proof['unmarked']
                    or row['denominator']!=2*row['n']**2 or row['bound']<0
                    or row['observed']/row['denominator']!=proof['concentration']['parent']):
                raise ValueError('Field bound does not belong to these training examples')
        def field_mean(key):
            return mean(Fraction(row[key],row['denominator']) for row in fields.values())
        observed,change = field_mean('observed'),field_mean('bound')
        low,high = max(Fraction(),observed-change),min(Fraction(1),observed+change)
        ceiling = 1-low/high if high else None
        reports[g] = dict(observed=float(observed),max_change=float(change),lower=float(low),upper=float(high),
                          best_possible_reduction=float(ceiling) if ceiling is not None else None,
                          exact=dict(lower=str(low),upper=str(high)),
                          ruled_out=low>(1-required)*high)
    impossible = sorted(g for g,v in reports.items() if v['ruled_out'])
    return dict(records=records,folds=reports,ruled_out=impossible,
                disposition='infeasible' if impossible else 'needs_assignment_test',
                settings=settings)


def pipeline(data,release,settings,active):
    def compute(g,kind,out):
        return inspect(data,g,release,settings['logit_width'])
    jobs = [(g,'dispersion') for g in GROUPS]
    bound = active.stage('bound',jobs,compute)
    records = {g:bound[g,k][1] for g,k in jobs}
    if active.replay and any(compute(g,k,None)!=records[g] for g,k in jobs):
        raise ValueError('The row-level feasibility certificate did not reproduce')
    return summarize(records,release,settings)
