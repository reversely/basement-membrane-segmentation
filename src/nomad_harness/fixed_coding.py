"""Controller-side fixed-study adapter to the scoped research API."""
import ast
from contextlib import contextmanager
import json

from . import implementation_design
from .cycle import WORK, pin
from .data import GROUPS
from .research import AgentSession, ResearchStore, _sources, digest as revision_hash
from .trial_control import digest, read, slug


PARENT = """import torch


def penalty(fields):
    return torch.cat(fields).sum() * 0.0
"""


class FixedStore(ResearchStore):
    """Separate database and visibility. No adaptive context can inspect fixed evidence."""
    evidence_scope = 'fixed'

    def split_count(self,brief):
        if (brief['family']!='fixed-loss' or brief['contract'].get('scope')!='fixed-exploratory'
                or brief['contract'].get('parent')!='fixed-classifier'
                or brief['arms']!=['unchanged','penalty'] or brief['write_scope']!=['penalty.py']
                or brief['implementations']!={'unchanged':'parent','penalty':'candidate'}
                or brief['parent_files']!={'penalty.py':PARENT}):
            raise ValueError('Not an authorized fixed-loss study')
        return len(GROUPS)


def scope(assignment):
    return 'fixed-'+digest(assignment)[:24]


def aliases(assignment):
    return {g:'split-'+digest([digest(assignment),g])[:16] for g in GROUPS}


@contextmanager
def store_for(folder,assignment):
    key = scope(assignment)
    store = FixedStore(WORK/slug(folder.name)/'implementation'/key/'research.sqlite')
    try:
        yield store,key
    finally:
        store.close()


def brief(folder,assignment):
    policy,_ = implementation_design.rules(folder)
    q,v = assignment['question'],assignment['decision']
    family = v['operator']
    contract = dict(scope=policy['scope'],parent='fixed-classifier',operator=family,
                    objective=q['available'][family]['objective'],
                    interface='penalty(fields) receives a nonempty tuple of 1D torch tensors of logits, one per '
                              'drawing, and returns one scalar Tensor. An empty drawing has a zero-length tensor. '
                              'Return a differentiable zero on an entirely empty batch. Preserve dtype and input. '
                              'Do not detach the selected values. No randomness, parameters, I/O or state.',
                    tie_rule='For the weakest quarter concatenate all fields, rank by detached current sigmoid '
                            'probability in ascending stable order and round the quarter count up. For skeleton '
                            'recall weight each nonempty drawing equally. Apply only the selected objective.',
                    tests='Pytest functions receive a training_logits fixture with real nonempty CPU tensors, '
                          'one per training drawing. Use only these values, slices, permutations and gradients.')
    files = {'penalty.py':PARENT}
    key = scope(assignment)
    specification = dict(question=q['proposal']['change'],family='fixed-loss',parent_hash=revision_hash(files),
            parent_files=files,write_scope=['penalty.py'],evidence_ids=[key+'-observation'],
            arms=policy['arms'],implementations=dict(unchanged='parent',penalty='candidate'),
            comparisons=[['penalty','unchanged']],splits=sorted(aliases(assignment).values()),
            predictions=[v['prediction'],v['reject_if']],contract=contract,priority=0)
    budget = policy['limits']
    reservation = dict(fits=q['fits'],cpu_seconds=budget['max_cpu_hours']*3600,wall_seconds=budget['max_seconds'],
               storage_bytes=int(budget['max_gb']*1e9),
               agent_tokens=policy['review']['attempts_per_review']*sum(policy['review']['max_'+k]
                             for k in ('input_tokens','output_tokens')))
    observation = dict(metric=q['trigger'].split('/')[-1],negative_effects=list(q['recurring'].values()),
                       change=q['proposal']['change'],control=q['proposal']['control'],sources=q['proposal']['sources'])
    return specification,reservation,observation


def prepare(store,key,folder,assignment):
    spec,budget,observation = brief(folder,assignment)
    identifier = key+'-objective'
    db = store.db
    if not db.execute('SELECT 1 FROM searches WHERE id=?',(key,)).fetchone():
        store.add_search(key,budget)
    e = spec['evidence_ids'][0]
    if not db.execute('SELECT 1 FROM evidence WHERE id=?',(e,)).fetchone():
        store.publish_evidence(e,key,observation,'fixed')
    session = AgentSession(store,key)
    if session.inspect(e)['evidence']!=observation:
        raise ValueError('Changed fixed evidence')
    row = db.execute('SELECT * FROM briefs WHERE id=?',(identifier,)).fetchone()
    if not row:
        store.add_brief(identifier,key,spec,budget)
        row = db.execute('SELECT * FROM briefs WHERE id=?',(identifier,)).fetchone()
    if json.loads(row['payload'])!=spec or json.loads(row['reservation'])!=budget:
        raise ValueError('Changed implementation brief')
    return session,row


def check_source(source,test=False):
    tree = ast.parse(source)
    modules = {'torch'}|({'pytest','penalty'} if test else set())
    functions = [x for x in tree.body if isinstance(x,ast.FunctionDef)]
    if (not functions or test and not any(f.name.startswith('test_') and
            any(x.arg=='training_logits' for x in f.args.args) for f in functions)
            or not test and [f.name for f in functions]!=['penalty']):
        raise ValueError('Missing required function or real-data tests')
    for node in ast.walk(tree):
        if isinstance(node,ast.Import) and any(x.name.split('.')[0] not in modules for x in node.names):
            raise ValueError('Unapproved dependency')
        if isinstance(node,ast.ImportFrom) and (node.level or (node.module or '').split('.')[0] not in modules):
            raise ValueError('Unapproved dependency')
        if (isinstance(node,ast.Attribute) and (node.attr.startswith('_') or node.attr in ('save','load'))
                or isinstance(node,ast.Name) and node.id in ('open','compile','exec','eval','__import__')):
            raise ValueError('The loss must be a self-contained numeric function')


def author(lane,assignment,folder):
    from .coding_agent import source_turn
    key = scope(assignment)
    with store_for(lane.public,assignment) as (store,_):
        session,row = prepare(store,key,lane.public,assignment)
        if not (folder/'submission.json').is_file():
            code = source_turn(lane,session,row,check_source)
            pin(folder/'submission.json',code)
        result = store.db.execute('SELECT * FROM submissions WHERE brief=?',(row['id'],)).fetchone()
        if not result:
            raise ValueError('No fixed implementation submitted')
        submission = read(folder/'submission.json')
        if (result['revision']!=submission['revision'] or submission['scope']!=key
                or json.loads(result['patch'])!=submission['patch'] or json.loads(result['tests'])!=submission['tests']
                or json.loads(result['estimate'])!=submission['estimate']):
            raise ValueError('Fixed submission changed')
        _sources(row['id'],json.loads(row['payload']),result)
        return submission
