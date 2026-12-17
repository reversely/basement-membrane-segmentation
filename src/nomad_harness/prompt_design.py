"""Register the investigator's CoFi comparison against real lung acquisition groups."""
from . import reference_cycle
from .data import GROUPS, MARKED
from .trial_control import PUBLIC, digest, read, slug, source


STUDY = reference_cycle.STUDY


def rules(root):
    spec = read(root/'prompt-transfer.json')
    if (spec['scope']!='fixed-exploratory' or spec['version']!=1
            or spec['admit']!='reviewed-upstream-compare' or spec['source']!='cofi'
            or spec['support']['images']!=3 or not spec['support']['distinct_training_groups']
            or spec['support']['draws']!=1 or spec['limits']['max_fits']!=len(GROUPS)
            or spec['native_masks']!=['coarse','area','extent','unpruned','source','protected']
            or spec['safeguards']!=['source','unpruned'] or (spec['primary'],spec['control'])!=('protected','source')
            or spec['decoder']!=dict(model='vit_h',multimask_output=False,foreground=.9,count=20,pool_factor=10)
            or spec['training']!=dict(model='DeepLabV3Wrapper',input_channels=1,output_channels=1,size=[512,512],
                  epochs=60,batch_size=1,optimizer='Adam',learning_rate=1e-4,bce=.7,soft_dice=.3,freeze_batchnorm=True)):
        raise ValueError('Unsupported CoFi transfer policy')
    return spec,digest(dict(policy=spec,protocol=source(root/'prompt-transfer.md')))


def folds(support):
    result = {}
    for fold in GROUPS:
        def rank(role,k):
            return digest([support['seed'],fold,role,k]),k
        available = sorted((g for g in GROUPS if g!=fold),key=lambda g:rank('group',g))
        train = [min((f for f,m in MARKED.items() if m['group']==g),key=lambda f:rank('field',f))
                 for g in available[:support['images']]]
        test = sorted(f for f,m in MARKED.items() if m['group']==fold)
        if (len(train)!=support['images'] or len({MARKED[f]['group'] for f in train})!=len(train)
                or set(train)&set(test) or not test):
            raise ValueError('Unmatched or contaminated three-image support')
        result[fold] = dict(train=train,test=test,fit_seed=int(rank('fit',fold)[0][:8],16),
                            point_seeds={f:int(rank('points',f)[0][:8],16) for f in test})
    return result


def reviewed(root,spec):
    original,identity = reference_cycle.rules(root)
    folder = root/'references'/slug(spec['source'])
    plan,audit,question,report = (read(folder/(k+'.json')) for k in ('registration','audit','proposal','review'))
    outcome = report['review']
    if (plan['policy']!=identity or plan['trigger']!=reference_cycle.trigger(root,original,plan['origins'])
            or plan['reference']!=read(STUDY/'reference.json') or plan['audit_sources']!=reference_cycle.sources()
            or plan['filters']!=original['filters'] or plan['study']!=original['study']
            or audit['registration']!=digest(plan) or audit['result']!=digest(audit['fields'])
            or question['audit']!=digest(audit)
            or question['packet']!=digest(reference_cycle.brief(original,plan,audit))
            or question['response_digest']!=digest(question['hypotheses'])
            or report['proposal']!=digest(question) or report['response_digest']!=digest(outcome)):
        raise ValueError('Changed original investigation')
    reference_cycle.validate_drawings(audit['fields'],plan['filters'])
    queries = read(folder/'queries.json')
    records = [read(folder/(slug(q['id'])+'.json')) for q in queries]
    returned = {p['id'] for r in records for p in r['papers']}
    included = {r['id'] for r in outcome['screening'] if r['status']=='included'}
    if ([q['arguments']['query'] for q in queries]!=question['hypotheses']['queries']
            or [digest(r) for r in records]!=report['searches']
            or any(r['server']!='valency' or r['plan']!=digest(question) or r['query']!=q
                   for r,q in zip(records,queries,strict=True))
            or set(outcome['sources'])-included or not outcome['sources']
            or returned!={r['id'] for r in outcome['screening']} or len(returned)!=len(outcome['screening'])):
        raise ValueError('Incomplete literature inspection')
    if 'revision' in report:
        old,revision = report['rejected'],report['revision']
        binding = revision['decision']
        if (digest(old['draft'])!=old['response_digest'] or digest(binding)!=revision['response_digest']
                or binding['action']!='bind' or dict(old['draft'],sources=binding['sources'])!=outcome):
            raise ValueError('Citation revision cannot change the scientific proposal')
    return plan,report


def design(root):
    spec,identity = rules(root)
    plan,report = reviewed(root,spec)
    if report['review']['action']!='compare':
        raise ValueError('The responsible investigator did not authorize a controlled comparison')
    baseline = plan['trigger']
    trial = read(PUBLIC/slug(baseline['trial'])/'design.json')
    if trial['study']!=plan['study'] or trial['search']!='all' or 'overlap-'+trial['primary']!=baseline['arm']:
        raise ValueError('Different scope for the five-region parent')
    return dict(operator='prompt-transfer',proposal=slug(spec['trial']),cycle=root.name,area=spec['area'],
             study=plan['study'],parent=trial['parent'],source_trial=baseline['trial'],motivation=baseline,
             raw_parent='coarse',review=digest(report),policy=identity,search='all',reference=plan['reference'],
             folds=folds(spec['support']),seed_offset=spec['support']['seed'],training=spec['training'],
             filters=plan['filters'],decoder=spec['decoder'],arms=spec['native_masks'],primary=spec['primary'],
             control=spec['control'],safeguards=spec['safeguards'],threads=spec['threads'],limits=spec['limits'],
             checkpoints=read(STUDY/'checkpoints.json'))
