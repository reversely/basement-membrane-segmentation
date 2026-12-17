"""Open aligned grid controls on loss of a route or retrieval advantage."""
import json
from pathlib import Path
from statistics import mean

from .data import GROUPS, MARKED, MANIFEST, _read_array
from .encoder import identity, sha256
from .engine import root_for, verify_committed_artifacts
from .grid_features import OFFSETS, features
from .ledger import Ledger
from .progress import progress
from .provenance import verify_runtime
from .smoothing import write_record


def delta(before, after):
    if None in before or None in after:
        return None
    return mean(a-b for a,b in zip(after,before,strict=True))


def discriminate(fields):
    def diff(a,b,key):
        return delta([row[b][key] for row in fields.values()],[row[a][key] for row in fields.values()])
    effects = {key:diff('W+E','W',key) for key in ('P','Q10','R','F')}
    losses = [k for k in ('P','Q10') if effects[k] is not None and effects[k]<0]
    aligned = {}
    actions = set()
    for metric in ('R','F'):
        if losses and effects[metric] is not None and effects[metric]>0:
            gap = diff('shift_E','W',metric)
            loss = diff('W+E','shift_E',metric)
            if gap is None or loss is None:
                continue
            aligned[metric] = dict(displaced_vs_W=gap,aligned_vs_displaced=loss)
            if gap>0:
                actions.add('N')
            if loss>0:
                actions.add('G')
    return dict(effects=effects,losses=losses,alignment=aligned,actions=sorted(actions))


def plan(root,search):
    source = root/'mechanisms'/(search+'.json')
    base = json.loads(source.read_text())
    control = json.loads((root/'controls'/(search+'.json')).read_text())
    if (control['search']!=search or base['search']!=search or control['source']!=sha256(source)
            or set(base['fields'])!=set(GROUPS)-{search}):
        raise ValueError('Source mismatch in alignment test')
    rows = {}
    for fold,records in base['fields'].items():
        if set(records)!={k for k,v in MARKED.items() if v['group']==fold}:
            raise ValueError('Incomplete validation partition')
        fields = rows[fold] = {}
        for field,arms in records.items():
            obs = fields[field] = {}
            for m in ('W','W+E','E'):
                path = root/'review'/search/fold/m/(field+'.json')
                receipt = json.loads(path.read_text())
                if (receipt['score_hash']!=arms[m]['score_hash'] or receipt['field']!=field
                        or receipt['job']!=f'inner/{search}/{fold}/{m}/0'
                        or sha256(path.with_suffix('.proposals.json'))!=receipt['pool_hash']):
                    raise ValueError('Changed review source')
                obs[m] = dict(P=arms[m]['P'],R=arms[m]['0.02']['R'],F=arms[m]['0.02']['F'],
                              Q10=receipt['results']['contrast']['summary']['Q10']['value'],
                              review=sha256(path),score=arms[m]['score_hash'])
            obs['shift_E'] = control['fields'][fold][field]['shift_E']
    findings = {f:discriminate(v) for f,v in rows.items()}
    observed = {a:sorted(f for f,v in findings.items() if a in v['actions']) for a in ('G','N')}
    return dict(search=search,fields=rows,regions=findings,grid=observed['G'],
                expansion=observed['N'],refit_expansion=len(observed['N'])>=2,
                hypothesis='Changing token alignment reverses the interior route effect or disrupts seams.',
                implementation=sha256(__file__))


def prepare(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Requires development scores')
    verify_runtime(config['runtime'])
    ledger = Ledger(root/'ledger.sqlite')
    try:
        verify_committed_artifacts(ledger)
    finally:
        ledger.close()
    encoder = config['encoder_identity']
    if identity(Path(config['encoder_checkpoint']),encoder['checkpoint_sha256'])!=encoder:
        raise ValueError('Changed encoder')
    directory = root/'grid'
    directory.mkdir(exist_ok=True)
    plans = [plan(root,s) for s in GROUPS]
    fields = sorted({f for p in plans if p['grid'] for records in p['fields'].values() for f in records})
    with progress(root,'grid-features','Extracting shifted encoder grids',len(fields)*len(OFFSETS)) as update:
        for p in plans:
            path = directory/(p['search']+'.plan.json')
            if path.exists() and json.loads(path.read_text())!=p:
                raise ValueError('Grid intervention changed')
            write_record(path,p)
            print(p['search'],'grid',p['grid'],'expansion',p['expansion'],flush=True)
        done,models = 0,{}
        for field in fields:
            image = _read_array(Path(config['data_root']),MARKED[field]['image'],tuple(MANIFEST['shape_yx']))
            for offset in OFFSETS:
                label = f'{field}, {offset} pixel origin shift'
                update(done,label)
                features(config,directory/'features',image,models,offset,
                         update=lambda i,n:update(done,f'{label}, tile {i} of {n}'))
                done += 1
