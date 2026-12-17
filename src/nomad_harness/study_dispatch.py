"""Translate a scoped ledger lease into one role call. No research choices here."""
from . import study_products, study_roles
from .study_recipe import Procedure
from .study_roles import Split


def request(queue, lease, *, candidate=None, locks=None):
    if lease['role'] == 'observe':
        if candidate is not None or locks is not None or not queue._matches(lease):
            raise ValueError('Foreign or stale observation lease')
        name, field = lease['comparison'], lease['field']
        fold = study_roles.MARKED[field]['group']
        return dict(role='observe', arguments=dict(search=queue.authorization(name)['search'],
                    fold=fold,field=field,products=queue.products(name,fold)[fold]))
    key = lease['job']
    spec = queue.spec(key)
    split = Split(**spec['split'])
    if not queue._matches(lease) or (spec['revision'] is None) != (candidate is None):
        raise ValueError('Stale lease or missing implementation revision')
    data = dict(role=lease['role'], field=lease['field'], spec=spec, candidate=candidate, locks=locks)
    if lease['role'] == 'calibrate':
        data['original'] = queue.fit(spec['reuse'])
    elif lease['role'] in ('infer', 'evaluate'):
        data['fit'] = queue.fit(key)
        if lease['role'] == 'evaluate':
            data['predictions'] = {f:queue.result(key, 'infer', f) for f in split.targets}
            # The evaluator consumes typed arrays and never receives the candidate source.
            del data['candidate']
    elif lease['role'] != 'fit':
        raise ValueError('Invalid split lease')
    return data


def execute(config, storage, data, *, models=None, progress=None, observe=None, runtime=None):
    spec = data['spec']
    split = Split(**spec['split'])
    procedure = Procedure(**spec['procedure'])
    if data['role'] == 'evaluate':
        return study_products.evaluate(config, storage, spec['method'], data['fit'], data['predictions'])
    options = dict(candidate=data['candidate'], locks=data['locks'], models=models,
                   progress=progress, observe=observe, runtime=runtime)
    if data['role'] in ('fit', 'calibrate'):
        return study_roles.train(config, storage, split, procedure, build=spec['build'],
                                 reuse=data.get('original'), **options)
    if data['role'] == 'infer':
        controlled = split.phase == 'inner' and procedure == Procedure('W+E')
        return study_roles.infer(config, storage, data['fit'], data['field'],
                                 alignment=controlled and data['field'] in study_roles.MARKED, **options)
    raise ValueError('Unrecognized numeric lease')
