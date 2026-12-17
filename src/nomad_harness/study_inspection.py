"""Bind a scheduled single-field operation to its checked parent and role grant."""
import time

from . import study_queue, study_roles as roles
from .data import MARKED
from .research import digest
from .study_recipe import Procedure


def batch(plan, reservation):
    roles.verify(plan)
    if (plan['id'] != reservation['action'] or reservation['brief'] != plan['brief']
            or plan['search'] != reservation['search']):
        raise ValueError('Different plan or reservation')
    stage = plan['stage']
    timing = reservation['kind'] == 'timing'
    if stage in ('sampling','contrast'):
        kind = 'probe'
    elif plan['family'] in ('T','V'):
        kind = 'worklist'
    elif plan.get('placement_only'):
        kind = 'placement'
    elif timing:
        kind = 'profile'
    elif stage == 'smoothing':
        kind = 'smoothing'
    else:
        kind = 'matched'
    items = {}
    def add(g,f,arm):
        method = arm or kind
        key = '/'.join((g,method,f))
        if key in items:
            raise ValueError('Repeated field operation')
        items[key] = dict(search=plan['search'],kind=kind,fold=g,field=f,arm=arm,
                          operation=plan['operations'][arm] if arm else None,timing=timing)
    if timing:
        task, = reservation['tasks'].values()
        arm, = [m for m,op in plan['operations'].items() if op==task['operation']]
        add(task['fold'],task['field'],arm)
    elif kind == 'probe':
        for task in reservation['tasks'].values():
            g = task['fold']
            for f in plan['fields'][g]:
                add(g,f,task['arm'])
    else:
        for g in plan['folds']:
            for field,row in MARKED.items():
                if row['group'] == g:
                    add(g,field,plan['arms'][0] if kind in ('worklist','placement') else None)
    if not items:
        raise ValueError('No field operations in admitted contrast')
    return items


def single_use(task):
    return task['kind'] in ('profile','probe','replay')


def inputs(queue, lease, context, candidate):
    """The trusted caller owns the ledger. The isolated process receives no task labels."""
    if lease['role']!='inspect' or not queue._matches(lease):
        raise ValueError('Stale operation request')
    name = lease['comparison']
    auth = queue.authorization(name)['authorization']
    task = auth['batch'][lease['field']]
    plan = auth['plan']
    g,f,m,kind = (task[k] for k in ('fold','field','arm','kind'))
    if task['search'] != context['search'] or task['search'] != plan['search']:
        raise ValueError('Foreign search context')
    data = dict(role='inspect',comparison=name,task=task)
    if kind == 'profile':
        recipe = Procedure(**plan['procedures'][m])
        reference = None
        if recipe.method=='N' or recipe.head != recipe:
            parent = 'W' if recipe.method=='N' else recipe.method
            reference = queue.fit(plan['control_jobs'][parent][g])
        args = dict(method=m,search=plan['search'],fold=g,field=f,procedure=recipe.record(),
                    reference=reference,candidate=candidate,build=plan['builds'][m],operation=task['operation'])
    elif kind == 'probe':
        from . import study_sampling_plan
        original = plan['probes'][m]['method']
        fit = queue.fit(plan['control_jobs'][original][g])
        if plan['stage']=='sampling':
            args = study_sampling_plan.inference(plan,m,g,f,fit)
        else:
            if plan['stage']!='contrast' or fit['receipt'] != plan['heads'][original][g]:
                raise ValueError('Different fitted state in the half-contrast check')
            args = dict(fit=fit,field=f,probe='half_contrast',alignment=False)
        args['candidate'] = candidate
    elif kind=='replay':
        key = plan['source_job']
        fit = queue.fit(key)
        expected = queue.result(key,'infer',f)
        if (fit['receipt'] != expected['fit'] or plan['expected'] != expected['receipt']
                or plan['replay']['field'] != f):
            raise ValueError('Saved replay target changed')
        args = dict(fit=fit,field=f,candidate=candidate,alignment=False)
        data['expected'] = expected
    else:
        if candidate is not None:
            raise ValueError('Trusted evaluator cannot receive a candidate')
        native = queue.products(context['benchmark'],g)
        original = queue.observations(context['benchmark'])[g][f]['reviews']
        if kind == 'matched':
            controls = {k:native[g][k] for k in plan['controls']}
            args = dict(plan=plan,fold=g,field=f,products={**controls,**queue.products(name,g)[g]})
        elif kind=='worklist':
            from . import study_worklist_plan
            products = dict(native[g])
            reviews = dict(original)
            if plan['map_method'] not in reviews:
                products.update(queue.products(context['smoothing_name'],g)[g])
                reviews.update(context['smoothing']['reviews'][g][f])
            args = study_worklist_plan.field_request(plan,g,f,products=products,reviews=reviews,
                                                     completed=context['worklists'])
        elif kind in ('placement','smoothing'):
            args = dict(plan=plan,fold=g,field=f,native_products=native)
            if kind=='placement':
                args.update(smoothing=context['smoothing'],products=queue.products(context['smoothing_name'],g))
            else:
                args.update(products=queue.products(name,g),reviews={g:{f:original}})
        else:
            raise ValueError('Unknown inspection kind')
    data['arguments'] = args
    return data


def execute(config, root, request, *, runtime, observe, progress):
    task = request['task']
    kind, args = task['kind'], request['arguments']
    started,cpu = time.monotonic(),time.process_time()
    if kind=='profile':
        from .study_probe import profile
        value = profile(config,root,args,observe=observe,progress=progress,runtime=runtime)
    elif kind in ('probe','replay'):
        value = roles.infer(config,root,**args,runtime=runtime,observe=observe,progress=progress)
        if kind=='replay':
            prior = request['expected']
            keys = ('field','fit','source','score','mask','probe')
            valid = all(value[k]==prior[k] for k in keys)
            value = roles.seal(dict(status='matched' if valid else 'failed',expected=prior['receipt'],
                                    measured=value['receipt'],source=value['source'],score=value['score'],
                                    mask=value['mask'],usage=value['usage']))
    elif kind=='matched':
        from .study_contrasts import observe as inspect
        value = inspect(config,root,**args)
    elif kind=='worklist':
        from .study_worklist_plan import observe as inspect
        value = inspect(config,root,args)
    elif kind in ('smoothing','placement'):
        from .study_placement_plan import observation, placement_observation
        function = placement_observation if kind=='placement' else observation
        value = function(config,root,**args)
    else:
        raise ValueError('Unregistered inspection operation')
    roles.verify(value)
    seconds = time.monotonic()-started
    usage = value.get('usage',{})
    # A cold call supplies timing only. Its result cannot enter a scientific decision.
    if task['timing']:
        value = roles.seal(dict(operation=task['operation'],field=task['field'],fold=task['fold'],
                                seconds=seconds,observation=value['receipt'],usage=usage))
    return roles.seal(dict(comparison=request['comparison'],task=digest(task),field=task['field'],
                           search=task['search'],seconds=seconds,cpu_seconds=time.process_time()-cpu
                           +usage.get('cpu_seconds',0),value=value))


def results(queue, name):
    auth = queue.authorization(name)['authorization']
    batch = auth['batch']
    plan = auth['plan']
    records = queue.inspections(name)
    if set(records) != set(batch):
        raise ValueError('Missing field checks')
    values = {g:{} for g in plan.get('folds',())}
    for key, item in records.items():
        roles.verify(item)
        task = batch[key]
        value = item['value']
        roles.verify(value)
        if item['task'] != digest(task) or item['comparison'] != name:
            raise ValueError('Field receipt changed')
        if task['timing'] or task['kind']=='replay':
            if len(records)!=1:
                raise ValueError('Expected one field measurement')
            return value
        g,f = task['fold'],task['field']
        if task['kind']=='probe':
            spec = plan['probes'][task['arm']]
            values[g].setdefault(f,{}).setdefault(spec['method'],{})[spec['probe']] = value
        else:
            values[g][f] = value
    return values
