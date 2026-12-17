"""Freeze a reviewed observation on existing records, resume it by field and publish once."""
import json
from pathlib import Path
import time
from datetime import datetime, timezone

from . import discontinuity
from .data import ROOT
from .supervision import lock_controller
from .valency import AREAS, digest, slug, write


EXPERIMENTS = AREAS.parent/'experiments'
OPERATORS = {'grid-discontinuity':discontinuity}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def identity(path):
    return digest(Path(path).read_text(encoding='utf-8'))


def prepare(identifier):
    folder = EXPERIMENTS/slug(identifier)
    design = read(folder/'design.json')
    area = AREAS/slug(design['area'])
    study = slug(design['study'])
    report = ROOT/'artifacts'/'reports'/study
    run = ROOT/'.nomad'/study
    if design['proposal']!=identifier or design['operator'] not in OPERATORS:
        raise ValueError('No approved observation operator for this design')
    op = OPERATORS[design['operator']]
    ideas = [p for p in read(area/'findings.json')['proposals'] if p['id']==identifier]
    if len(ideas)!=1 or ideas[0]['stage']!='diagnostic' or ideas[0]['depends_on']:
        raise ValueError('Only a reviewed diagnostic without outstanding prerequisites can be registered')
    idea = ideas[0]
    screened = {p['id'] for p in read(area/'screening.json') if p['status']=='included'}
    if not idea['sources'] or set(idea['sources'])-screened:
        raise ValueError('A diagnostic must refer to screened evidence')
    config = read(run/'config.json')
    comparison = read(report/'grid-interventions.json')[design['comparison']]
    receipts = read(report/'inner-receipts.json')
    inputs = op.inputs(run,config,design,comparison,receipts)
    plan = dict(design=design, protocol=identity(folder/'protocol.md'), proposal=digest(idea),
                comparison=digest(comparison), operator=identity(op.__file__), controller=identity(__file__),
                inputs=inputs)
    return folder,op,run,config,comparison,plan


def publish(path, record):
    if path.is_file():
        if digest(read(path))!=digest(record):
            raise ValueError('Immutable record differs at '+str(path))
    else:
        write(path,record)


def execute(identifier, action):
    if action not in ('register','execute','replay'):
        raise ValueError('Specify register, execute or replay')
    state = ROOT/'.nomad'/'observations'/slug(identifier)
    state.mkdir(parents=True,exist_ok=True)
    with (state/'controller.lock').open('a+b') as lock:
        lock_controller(lock)
        folder,op,run,config,comparison,plan = prepare(identifier)
        key = digest(plan)
        path,report = folder/'registration.json',folder/'results.json'
        inputs = plan['inputs']
        fields = inputs['fields']
        if action=='register':
            publish(path,plan)
            print('Registered',identifier,key,len(fields),'matched fields. No new measurements.')
            return
        if not path.exists() or digest(read(path))!=key:
            raise ValueError('Missing registration or changed observation design')
        if action=='replay' and not report.is_file():
            raise ValueError('No published observation to replay')
        if action=='execute' and report.is_file():
            prior = read(report)
            if prior['registration']!=key or digest(prior['results'])!=prior['result_digest']:
                raise ValueError('Changed observation report')
            print('Already published',identifier,prior['result_digest'])
            return
        rows = {}
        costs = []
        for index,(field,spec) in enumerate(sorted(fields.items()),1):
            path = state/key/(field+'.json')
            print(f'{identifier}   {index}/{len(fields)}   {spec["group"]}   {field}',flush=True)
            if action=='execute' and path.exists():
                saved = read(path)
                if saved['source']!=digest([key,field,spec]) or saved['digest']!=digest(saved['data']):
                    raise ValueError('Changed measurement checkpoint for '+field)
                rows[field] = saved['data']
                costs.append(saved['cost'])
                continue
            start,cpu = time.monotonic(),time.process_time()
            siblings = sorted(f for f,s in fields.items() if s['group']==spec['group'])
            result = op.measure(run,config,spec,inputs['grid'],field,siblings)
            if action=='execute':
                costs.append(dict(field=field,elapsed=time.monotonic()-start,cpu=time.process_time()-cpu))
                publish(path,dict(source=digest([key,field,spec]),digest=digest(result),data=result,cost=costs[-1]))
            rows[field] = result
        result = op.summarize(inputs,rows,comparison)
        record = dict(registration=key,result_digest=digest(result),results=result)
        if action=='replay':
            original = read(report)
            if any(original[k]!=v for k,v in record.items()):
                raise ValueError('Independent read of saved inputs disagrees with published observation')
            print('Replayed',identifier,record['result_digest'])
        else:
            record.update(completed=datetime.now(timezone.utc).isoformat(),field_costs=costs)
            publish(report,record)
            print('Published',identifier,record['result_digest'])
        print(json.dumps(result['mean'],allow_nan=False,indent=2))
