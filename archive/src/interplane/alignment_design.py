"""Reconstruct the ranking decision and independently approved input provenance."""
from pathlib import Path

from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import GROUPS, MANIFEST, MARKED
from nomad_harness.trial_control import digest, read, slug, source
from . import evidence_design, flank_alignment, selector_assessment, selector_design, successor


SEED = 'censored-tem-ranking'
BRANCH = 'alignment'
OPERATOR = 'flank-alignment'
ARMS = ('aligned','shifted','final')


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    if (plan['id']!=folder.name or plan['seeds']!=[SEED] or policy['kind']!=evidence_design.KIND
            or branch!=BRANCH or spec['operator']!=OPERATOR or spec['primary']!=ARMS[0]
            or spec['controls']!=list(ARMS[1:]) or Path(spec['evidence']).name!=spec['evidence']
            or spec['settings']!=dict(readout='final',shift='lower',link='expit')
            or spec['limits']['max_fits']!=0 or plan['limits']['additional_fits']!=0):
        raise ValueError('Require the frozen final readout, every shift and no new training')
    return plan,branch,spec


def released():
    reg,r = evidence_design.parent(SEED)
    d = reg['design']
    previous = PROGRAMS/slug(d['cycle'])
    if (d!=selector_design.authorized(previous) or d['operator']!=selector_design.OPERATOR
            or reg['manifest']!=digest(MANIFEST) or r['seal']!=digest(r['predictions'])
            or set(r['predictions'])!=set(reg['inputs']) or set(r['samples'])!=set(MARKED)
            or selector_assessment.summarize(r['predictions'],r['samples'])!=r['summary']):
        raise ValueError('The released ranking and its censored inputs must reproduce')
    return reg,r


def selection_packet(r):
    """The exact finite evidence shown to the original investigator."""
    s = r['summary']
    packet = {k:v for k,v in s.items() if k!='fields'}
    packet['fields'] = {f:dict(group=row['group'],available=row['available'],ceiling=row['ceiling'],
                               hits={a:v['hits'] for a,v in row['arms'].items()},
                               retained=len(row['arms']['late']['retained']),
                               gains=len(row['arms']['late']['gained']),losses=len(row['arms']['late']['lost']))
                        for f,row in s['fields'].items()}
    return packet


def question(folder):
    plan,branch,spec = specification(folder)
    reg,r = released()
    d = reg['design']
    root = PROGRAMS/d['cycle']/d['branch']
    follow = root/'followup'
    record = read(root/'interpretation.json')
    report = read(follow/'review.json')
    authority = successor.require(root,SEED)
    queries = read(follow/'queries.json')
    searches = [read(follow/f'search-{i}.json') for i in (1,2)]
    # Compare the already published measurement with the reviewed proposal.
    if (report['searches']!=list(map(digest,searches)) or queries!=[x['query'] for x in searches]
            or not all(x['server']=='valency' for x in searches)
            or report['interpretation']!=digest(record) or digest(report)!=spec['source_review']
            or record['packet']!=digest(selection_packet(r))
            or record['response_digest']!=digest(record['hypotheses'])):
        raise ValueError('The proposal is not bound to the two searches and the published ranking')
    lengths = {f:flank_alignment.geometry(v,r['predictions'][f])['length'] for f,v in reg['inputs'].items()}
    s = r['summary']
    effect = s['effects']['late']['actual']
    controls = s['scores']
    eligible = (s['prediction_met'] and r['prediction_met'] and effect['wins']==len(GROUPS)
                and controls['final']['hits']>controls['late']['hits'] and controls['final']['hits']<s['ceiling']
                and min(lengths.values())>1)
    return dict(branch=branch,name=slug(spec['trial']),source_trial=SEED,panel=digest(reg),outcome=digest(r),
                eligible=eligible,review=digest(report),authority=authority,offsets={f:v-1 for f,v in lengths.items()},
                prior={a:dict(hits=v['hits'],slots=v['slots'],marked=v['marked'],region_mean=v['region_mean'])
                       for a,v in controls.items()},regional_gain=effect['regions'],ceiling=s['ceiling'],
                proposal={k:report['review'][k] for k in ('change','control','prediction','reject_if','prerequisites')},
                plan=digest(plan),protocol=source(folder/'protocol.md'),evidence=source(evidence_design.MAPS/spec['evidence']),
                **{k:d[k] for k in ('study','search','seed_offset')})


def authorized(folder):
    plan,branch,spec = specification(folder)
    screen = read(folder/branch/'screening.json')
    decision = read(folder/branch/'assignment.json')
    q = question(folder)
    evidence_design.validate(decision['review'])
    if (not q['eligible'] or screen['question']!=q or decision['screening']!=digest(screen)
            or decision['review']['action']!='compare' or digest(decision['review'])!=decision['response_digest']):
        raise PermissionError('An independent decision is required for these profiles and controls')
    return dict(operator=OPERATOR,cycle=plan['id'],branch=branch,assignment=digest(decision),
                screening=digest(screen),area=spec['area'],proposal=q['name'],primary=ARMS[0],
                controls=list(ARMS[1:]),arms=list(ARMS),limits=spec['limits'],fits=0,settings=spec['settings'],
                **{k:q[k] for k in ('source_trial','panel','outcome','review','authority','offsets',
                                    'study','search','seed_offset')})
