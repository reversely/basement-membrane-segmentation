"""Score frozen grid changes on matching routes, sites and review budgets."""
import json
from pathlib import Path
import time

import numpy as np

from . import grid_evaluation, grid_inference, map_evidence
from .data import study_field
from .encoder import sha256
from .engine import root_for
from .evidence import reference
from .ledger import Ledger
from .progress import latest_event, progress
from .smoothing import write_record


def method(plan,action):
    return plan['parent']+'-G-'+action


def summarize(fields,plan,action):
    name = method(plan,action)
    paired = map_evidence.summarize(fields,plan['search'],name,plan['comparators'],parent=plan['parent'])
    for other,row in paired.items():
        regions = {f:grid_evaluation.pairing(records,name,other) for f,records in fields.items()}
        means = {part:map_evidence.aggregate(region[part] for region in regions.values())
                 for part in ('seam','interior','whole')}
        for fold,parts in regions.items():
            if any(row['regions'][fold][k]!=v for k,v in parts['whole'].items()):
                raise ValueError('Grid and whole-field measurements disagree')
        row['zones'] = dict(regions=regions,mean=means)
    zone = 'seam' if action=='overlap' else 'interior'
    regions = paired[plan['parent']]['zones']['regions']
    effects = {f:v[zone]['P'] for f,v in regions.items()}
    return dict(comparisons=paired,endpoint=zone,preference=effects,
                triggering={f:effects[f] for f in plan['questions'][action]},
                interpretation=map_evidence.classify_signs(effects))


def comparators(root,plan,fold,field,rows):
    parent = {}
    for name in plan['comparators']:
        job = rows[plan['search'],fold,name]
        receipt = json.loads(job['receipt'])
        path = root/'review'/plan['search']/fold/name/(field+'.json')
        reviewed = json.loads(path.read_text())
        if (reviewed['job']!=job['key'] or reviewed['score_hash']!=job['artifact_hash']
                or reviewed['pool_hash']!=sha256(path.with_suffix('.proposals.json'))
                or reviewed['field']!=field):
            raise ValueError('Unverified grid comparator')
        parent[name] = dict(job=job['key'],artifact=job['artifact_hash'],threshold=receipt['threshold'],
                            review=sha256(path),proposals=reviewed['pool_hash'])
    return parent


def evaluate(root,config,plan,action,fold,field,rows,output,original,directory):
    start,cpu = time.monotonic(),time.process_time()
    search = plan['search']
    name = method(plan,action)
    meta = comparators(root,plan,fold,field,rows)
    score = grid_inference.verified_score(root,field,output['fields'][field])
    scores,thresholds = {name:score},{name:output['threshold']}
    pools = {name:json.loads((directory/(field+'.proposals.json')).read_text())}
    for other,parent in meta.items():
        with np.load(root/'objects'/(parent['artifact']+'.npz'),allow_pickle=False) as data:
            scores[other] = data[field]
        thresholds[other] = parent['threshold']
        path = root/'review'/search/fold/other/(field+'.proposals.json')
        pools[other] = json.loads(path.read_text())
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = reference(image,truth,pitch)
    zones = grid_evaluation.partition(ref,image.shape)
    if original['route_ids']!=zones['ids'] or original['route_seam']!=zones['route_seam'].tolist():
        raise ValueError('Route partition changed after selecting the intervention')
    grid = {k:original['scores'][k] for k in meta}
    grid[name] = grid_evaluation.evaluate_map(score,output['threshold'],truth,ref,zones)
    info = map_evidence.inspect_maps(image,truth,ref,scores,thresholds,pools,name,plan['comparators'],
                                     directory/(field+'.json.gz'))
    for other in meta:
        review = json.loads((root/'review'/search/fold/other/(field+'.json')).read_text())
        if info['worklists'][other]!=review['results']['contrast']['summary']:
            raise ValueError('Baseline review list changed')
    return dict(field=field,method=name,assessment=info,scores=grid,parents=meta,
                inputs=sha256(directory/'outputs.json'),evaluator=sha256(__file__),
                implementation=map_evidence.source(),seconds=time.monotonic()-start,
                cpu_seconds=time.process_time()-cpu)


def check(record,root,plan,action,fold,field,rows,output,original,directory):
    name = method(plan,action)
    item = record['assessment']
    if (record['field']!=field or record['method']!=name or record['evaluator']!=sha256(__file__)
            or record['implementation']!=map_evidence.source()
            or sha256(directory/'outputs.json')!=record['inputs']
            or record['parents']!=comparators(root,plan,fold,field,rows)
            or item['details']!=sha256(directory/(field+'.json.gz'))
            or item['methods'][name]['threshold']!=output['threshold']):
        raise ValueError('Changed grid scoring record')
    for arm in (name,*plan['comparators']):
        result = record['scores'][arm]
        if arm!=name and result!=original['scores'][arm]:
            raise ValueError('Changed unshifted grid evidence')
        metrics = item['methods'][arm]
        if any(result['whole'][k]!=metrics[k] for k in ('dice','precision','recall','R','F','P','routes')):
            raise ValueError('Grid measurements disagree')
        seam = np.asarray(original['route_seam'],dtype=bool)
        choices = np.asarray(result['choices'])
        if choices.shape!=seam.shape or not np.isin(choices,[0,.5,1]).all():
            raise ValueError('Grid choices changed')
        for key,values in [('interior',choices[~seam]),('seam',choices[seam]),('whole',choices)]:
            obs = result[key]
            value = float(values.mean()) if len(values) else None
            if obs['routes']!=len(values) or obs['P']!=value:
                raise ValueError('Changed seam route preference')
    for other in plan['comparators']:
        diff = item['comparisons'][other]
        for key,v in diff['effects'].items():
            expected = (diff['shared'][key] if key in ('Err','displacement_nm') else
                        map_evidence.difference(item['methods'][name][key],item['methods'][other][key]))
            if expected!=v:
                raise ValueError('Changed paired effect')


def outputs(root,plans,config,rows):
    sources,records = {},{}
    for plan in plans:
        search = plan['search']
        for action in plan['questions']:
            for fold in plan['folds']:
                job = rows[search,fold,plan['parent']]
                records[search,action,fold] = grid_inference.verify_fold(
                    root,config,plan,action,fold,job,sources)
    return records


def reports(root,config,plans,rows,update=None):
    """The replay path only reads the sealed records. New scoring requires a progress writer."""
    verified = outputs(root,plans,config,rows)
    done,summaries = 0,{}
    for plan in plans:
        search = plan['search']
        baseline = json.loads((root/'grid'/search/'results.json').read_text())
        for action in plan['questions']:
            fields,calibration = {},{}
            directory = root/'grid-actions'/search/action
            for fold,test in plan['folds'].items():
                records = fields[fold] = {}
                output = verified[search,action,fold]
                calibration[fold] = output
                for field in test:
                    if update:
                        update(done,f'{search} sealed, {action}, scoring {field}')
                    path = directory/fold/(field+'.json')
                    original = baseline['fields'][fold][field]
                    if update and not path.exists():
                        result = evaluate(root,config,plan,action,fold,field,rows,output,original,path.parent)
                        check(result,root,plan,action,fold,field,rows,output,original,path.parent)
                        write_record(path,result)
                    record = json.loads(path.read_text())
                    check(record,root,plan,action,fold,field,rows,output,original,path.parent)
                    records[field] = record
                    done += 1
            summary = summarize(fields,plan,action)
            result = dict(plan=plan,action=action,fields=fields,summary=summary,calibration=calibration)
            report = directory/'results.json'
            if update and not report.exists():
                write_record(report,result)
            if json.loads(report.read_text())!=result:
                raise ValueError('Frozen grid intervention replay mismatch')
            summaries[search+'/'+action] = dict(preference=summary['preference'],
                effects={k:v['mean'] for k,v in summary['comparisons'].items()})
    return summaries


def replay(root,ledger):
    if not (root/'grid-actions').exists():
        return True,{}
    event_path = root/'operations'/'grid-score.jsonl'
    if not event_path.exists() or latest_event(event_path)['status']!='complete':
        return False,{}
    config,plans,rows = grid_inference.inputs(root,ledger)
    return True,reports(root,config,plans,rows)


def score(study_id):
    root = root_for(study_id)
    event = latest_event(root/'operations'/'grid-infer.jsonl')
    if not event or event['status']!='complete':
        raise ValueError('All validation maps must be sealed before scoring')
    ledger = Ledger(root/'ledger.sqlite')
    try:
        config,plans,rows = grid_inference.inputs(root,ledger)
    finally:
        ledger.close()
    count = sum(len(fields)*len(p['questions']) for p in plans for fields in p['folds'].values())
    with progress(root,'grid-score','Measuring frozen grid interventions',count) as update:
        reports(root,config,plans,rows,update)
