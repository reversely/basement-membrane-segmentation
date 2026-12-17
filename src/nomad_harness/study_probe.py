"""Measure one authorized operation on an actual image. Timing is never efficacy evidence."""
from pathlib import Path
import time

import numpy as np

from . import study_roles as roles
from .research import digest
from .study_recipe import Procedure


def profile(config, storage, request, *, observe, progress, runtime):
    start, cpu = time.monotonic(),time.process_time()
    field, recipe = request['field'], Procedure(**request['procedure'])
    split = roles.Split(request['search'],request['fold'],'adaptive')
    signature = {k:request[k] for k in ('method','procedure','build')}
    if (field not in split.targets or field not in roles.MARKED
            or digest(signature) != request['operation']):
        raise ValueError('Timing must use the reserved field and procedure')
    reference = request.get('reference')
    if reference is not None:
        roles.verify(reference)
        parent = recipe.head if recipe.method!='N' else Procedure('W')
        if (reference['procedure'] != parent.record() or not split.accepts_frozen(reference['split'])
                or reference['build'] != request['build']):
            raise ValueError('Unmatched timing reference')
    if (reference is not None) != (recipe != recipe.head or recipe.method=='N'):
        raise ValueError('Wrong timing grant')
    with roles._grant(storage,request.get('candidate'),request['build']) as (code, inputs, output):
        image,pitch = roles._clean(config,field,'original')
        plane = inputs/'input.npz'
        np.savez(plane,image=image,pitch=pitch)
        source = roles._source(config,storage,recipe,image,pitch,plane,{},progress)
        if reference:
            roles._mount_state(storage,inputs,reference)
        call = dict(role='profile',procedure=recipe.record(),revision=request.get('candidate') is not None)
        usage = roles._call(config,code,inputs,output,call,['seconds'],observe,runtime)
        seconds = roles.role_numeric.array(output/'seconds.npy',(),np.float64).item()
        if not 0 < seconds <= usage['worker_seconds']:
            raise ValueError('Invalid measured operation duration')
    return roles.seal(dict(operation=request['operation'],field=field,split=request['fold'],source=source,
                           implementation=signature, kernel_seconds=seconds,usage=usage,
                           seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu+usage['cpu_seconds']))


def projection(profile, plan, task, measured, usage):
    """Charge one measured field per applicable input plus the benchmark overhead."""
    from . import study_meter as meter
    roles.verify(measured)
    if (measured['operation'] != task['operation'] or measured['field'] != task['field']
            or task['fold'] != roles.MARKED[task['field']]['group']
            or task['operation'] not in plan['operations'].values()):
        raise ValueError('Timing record outside the scoped operation')
    estimates = meter.forecast(profile)
    base = estimates['roles']
    worker = measured['seconds']
    if plan['stage'] in ('sampling','contrast') or plan['family'] in ('T','V') or plan.get('placement_only'):
        units, cost = 1, usage
    else:
        # Fit schedules use one complete split per unit. This upper envelope includes
        # extraction on training planes, repeat inference and held-out measurement.
        splits = [roles.Split(plan['search'],fold,'adaptive') for fold in plan['folds']]
        units = max(len(z.training)+len(z.targets) for z in splits)
        held = max(len(set(z.targets)&roles.MARKED.keys()) for z in splits)
        targets = max(len(z.targets) for z in splits)
        cost = meter._sum([meter._times(usage,units),base['fit'],meter._times(base['infer'],targets),
                           meter._times(base['evaluate'],held),meter._times(base['observe'],held)])
    return dict(search=plan['search'],operation=task['operation'],cost=cost,
                worker_seconds=worker*units,receipt=measured['receipt'])
