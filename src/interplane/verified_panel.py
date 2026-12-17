"""Reopen the archived trained panel with the same verified sources and optimizer."""
from nomad_harness import fixed_coding, frontier_fitting, frontier_trial
from nomad_harness.cycle_records import checked_result
from nomad_harness.trial_control import PUBLIC, digest, read, slug


def load(name):
    previous,q,assignment,root,parent = frontier_trial.setup(slug(name))
    if read(PUBLIC/name/'registration.json')!=previous:
        raise ValueError('Released panel no longer matches the original scientific implementation')
    release = checked_result(name,digest(previous))
    if release is None:
        raise ValueError('Training inputs require an independently released parent')
    patch = read(root/'implementations'/q['implementation']/'submission.json')['patch']
    with fixed_coding.store_for(root,assignment) as (store,scope):
        for alias in fixed_coding.aliases(assignment).values():
            if store.fit_source(scope+'-objective/penalty/'+alias)!=patch:
                raise ValueError('Changed supervision implementation')
    return previous,release['results'],(q,patch,parent)


def training(previous,context):
    data = frontier_fitting.Training(previous['design'],*context)
    data.inherited = {}
    if data.folds!=previous['inputs'] or digest(data.config['encoder_identity'])!=previous['encoder']:
        raise ValueError('Wrong folds or feature source for the released panel')
    return data
