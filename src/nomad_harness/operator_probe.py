"""Apply the registered brightness intervention to the actual accepted revision."""
import json
from pathlib import Path
import shutil
import time

import numpy as np

from . import contrast_probe, map_evidence, operator_evidence, role_numeric
from .data import MANIFEST, MARKED, _read_array, study_field
from .encoder import sha256
from .engine import root_for
from .evidence import reference
from .ledger import digest_bytes
from .methods import predict
from .progress import progress
from .research import ResearchStore, digest
from .smoothing import measure, write_record


def changed_input(config,field):
    spec = MARKED[field]['image']
    image = _read_array(Path(config['data_root']),spec,tuple(MANIFEST['shape_yx']))
    return contrast_probe.half_contrast(image),spec['axis_i_step_nm']


def probe(config,storage,source,arm,field):
    start,cpu = time.monotonic(),time.process_time()
    fit = arm['parts']['fit']
    if (fit['source']!=digest(source) or field not in arm['parts'] or field in fit['training']
            or MARKED[field]['group']!=fit['validation'] or fit['recipe']!=role_numeric.recipe()):
        raise ValueError('Invalid frozen operator assignment')
    image,pitch = changed_input(config,field)
    state = storage/'objects'/(fit['fit']+'.npz')
    if sha256(state)!=fit['fit']:
        raise ValueError('Model changed before contrast probe')
    model = role_numeric.checked_model(state,fit['operator'])
    with role_numeric.materialize(storage,source) as (bundle,data,out):
        np.savez(data/'input.npz',image=image,pitch=pitch)
        shutil.copyfile(state,data/'state.npz')
        np.save(data/'threshold.npy',np.asarray(fit['threshold'],dtype=np.float64),allow_pickle=False)
        usage = role_numeric.invoke(bundle,data,out,'infer',fit['operator'],config['worker_timeout_seconds'],
                                    ['score.npy','mask.npy'])
        score = role_numeric.array(out/'score.npy',image.shape,np.float32)
        mask = role_numeric.array(out/'mask.npy',image.shape,np.bool_)
        if (not np.array_equal(score,predict(image,pitch,model,'study'))
                or not np.array_equal(mask,score>=fit['threshold'])):
            raise ValueError('Half-contrast inference failed independent verification')
        return dict(model=fit['fit'],producer=digest(arm),field=field,inputs=digest_bytes(image.tobytes()),
                    source=sha256(__file__),transformation=sha256(contrast_probe.__file__),
                    score=role_numeric.publish(storage/'objects',out/'score.npy'),
                    mask=role_numeric.publish(storage/'objects',out/'mask.npy'),usage=usage,
                    seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu+usage['cpu_seconds'])


def verify(config,storage,item,field,arm):
    fit = arm['parts']['fit']
    if (item['source']!=sha256(__file__) or item['transformation']!=sha256(contrast_probe.__file__)
            or item['field']!=field or item['model']!=fit['fit'] or item['producer']!=digest(arm)
            or item['inputs']!=digest_bytes(changed_input(config,field)[0].tobytes())):
        raise ValueError('Changed frozen intervention input')
    for key in ('mask','score'):
        if sha256(storage/'objects'/(item[key]+'.npy'))!=item[key]:
            raise ValueError('Changed frozen output')


def compare(config,storage,field,rows,raw):
    image,truth,pitch = study_field(field,Path(config['data_root']))
    ref = reference(image,truth,pitch)
    observations = {}
    for name,item in rows.items():
        original = raw['assessment']['methods'][name]
        score = operator_evidence.read_output(storage,item)
        edited,_ = measure(score,truth,ref,original['threshold'])
        observations[name] = dict(half=edited,original={k:original[k] for k in edited},
                                  score_bytes=digest_bytes(score.tobytes()))
    return observations


def decision(fields,original):
    """Signed support for both predictions. Repetition of the same failed test is excluded."""
    arms = next(iter(original['records'].values()))
    candidates = original['summary']['effects']
    variants,controls = set(arms)-set(candidates),set(arms)&set(candidates)
    if len(variants)!=1 or len(controls)!=1 or fields.keys()!=original['fields'].keys():
        raise ValueError('Unmatched brightness intervention')
    local,control = variants.pop(),controls.pop()
    effects = {}
    for fold,records in fields.items():
        if records.keys()!=original['fields'][fold].keys():
            raise ValueError('Missing paired validation appearance')
        effects[fold] = contrast_probe.average(
            contrast_probe.paired_field(v[local],v[control]) for v in records.values())
        for metric in ('dice','precision','recall','R','F','P'):
            if effects[fold]['original'][metric]!=candidates[control]['regions'][fold][metric]:
                raise ValueError('Native endpoint changed under frozen probe')
    signs = {key:map_evidence.classify_signs({f:row[key] for f,row in effects.items()})
             for key in ('R_retention','F_retention')}
    signs['F'] = map_evidence.classify_signs({f:row['original']['F'] for f,row in effects.items()})
    interpretation = {f:contrast_probe.interpret(v) for f,v in effects.items()}
    follow_up = {}
    for comparator,pair in candidates.items():
        regional = pair['diagnosis']
        observations = {}
        for action in ('B','D'):
            for test in ('decision','recall'):
                groups = sorted(f for f,r in regional.items() if action in r[test]['actions'])
                if groups:
                    observations[action+'/'+test] = dict(regions=groups,refit=action!='B' and len(groups)>=2,
                        reason='Existing brightness test' if action=='B' else
                               'Recurring loss' if len(groups)>=2 else 'One development region')
        follow_up[comparator] = observations
    return dict(regions=effects,mean=contrast_probe.average(effects.values()),signs=signs,
                interpretation=interpretation,subsequent=follow_up)


def run(study_id,search,replay=False):
    root = root_for(study_id)
    original = operator_evidence.run(study_id,search,replay=True)
    config = json.loads((root/'config.json').read_text())
    storage = root/'verification'/search
    directory = storage/'probe'
    binding = original['binding']
    store = ResearchStore(root/'research.sqlite')
    try:
        def generate(update=None):
            results,done = {},0
            for fold,records in original['fields'].items():
                arms = original['records'][fold]
                results[fold] = {}
                for field in records:
                    items = results[fold][field] = {}
                    for name,arm in arms.items():
                        path = directory/name/(field+'.json')
                        if update:
                            update(done,f'Frozen {name} on {field}')
                            if not path.is_file():
                                path.parent.mkdir(exist_ok=True,parents=True)
                                source = store.fit_source(arm['job'])
                                write_record(path,probe(config,storage,source,arm,field))
                        item = items[name] = json.loads(path.read_text())
                        verify(config,storage,item,field,arm)
                        done += 1
            return results
        if replay:
            outputs = generate()
        else:
            total = sum(len(v)*len(original['records'][f]) for f,v in original['fields'].items())
            with progress(root,'operator-probe','Testing accepted revisions at half contrast',total) as update:
                outputs = generate(update)
        fields = {}
        for fold,rows in outputs.items():
            fields[fold] = {}
            for field,items in rows.items():
                path = directory/(field+'.json')
                if not replay and not path.exists():
                    write_record(path,compare(config,storage,field,items,original['fields'][fold][field]))
                fields[fold][field] = json.loads(path.read_text())
        summary = decision(fields,original)
        result = dict(summary=summary,fields=fields,outputs=outputs,baseline=digest(original))
        path = directory/'results.json'
        if not replay and not path.exists():
            write_record(path,result)
        if json.loads(path.read_text())!=result:
            raise ValueError('Changed operator probe summary')
        event = dict(brief=binding['id'],digest=digest(result),summary=summary)
        prior = [json.loads(r[0]) for r in store.db.execute(
            "SELECT payload FROM history WHERE search=? AND kind='operator_probe'",(binding['scope'],))]
        if not prior and not replay:
            with store.db:
                store.record(binding['scope'],'operator_probe',event)
        elif prior!=[event]:
            raise ValueError('Probe history mismatch')
        print(json.dumps(summary['interpretation']),flush=True)
        return result
    finally:
        store.close()
