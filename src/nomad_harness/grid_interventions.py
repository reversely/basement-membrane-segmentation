"""Authorise only the frozen map interventions released by the grid evidence."""
import json
from pathlib import Path

from . import grid_evaluation, grid_features
from .data import GROUPS, MANIFEST, MARKED, _read_array
from .encoder import CORE, identity, sha256
from .engine import root_for, verify_committed_artifacts
from .ledger import Ledger
from .progress import progress
from .provenance import verify_runtime
from .smoothing import write_record


def plan(root,search,actions):
    path = root/'grid'/search/'results.json'
    report = json.loads(path.read_text())
    if (report['search']!=search or report['evidence']['actions']!=actions or
            grid_evaluation.summarize(report['fields'],search)!=report['evidence']):
        raise ValueError('Inconsistent grid action')
    return dict(search=search,source=sha256(path),parent='W+E',comparators=['W+E','W'],
                questions={k:v for k,v in actions.items() if v},
                folds={fold:sorted(f for f,v in MARKED.items() if v['group']==fold)
                       for fold in GROUPS if fold!=search},
                hypotheses={
                    'overlap':'Overlapping cores improve route preference near the original seams.',
                    'average':'Averaging the aligned half-token map improves interior route preference.'
                },calibration='Recalibrate on the three training groups in each split.',
                parent_heads={fold:next(iter(fields.values()))['heads']['W+E']
                              for fold,fields in report['fields'].items()},
                offset=grid_features.OFFSETS[0],stride=CORE//2,preparation=sha256(__file__),
                projection=sha256(grid_features.__file__),partition=sha256(grid_evaluation.__file__))


def plans(root,ledger):
    complete,decisions = grid_evaluation.replay(root,ledger)
    if not complete or not (root/'grid').is_dir():
        raise ValueError('Finish the frozen grid comparison')
    return [plan(root,s,a) for s,a in decisions.items() if any(a.values())]


def prepare(study_id):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development':
        raise ValueError('Requires a development run')
    verify_runtime(config['runtime'])
    encoder = config['encoder_identity']
    if identity(Path(config['encoder_checkpoint']),encoder['checkpoint_sha256'])!=encoder:
        raise ValueError('Changed encoder')
    ledger = Ledger(root/'ledger.sqlite')
    try:
        verify_committed_artifacts(ledger)
        work = plans(root,ledger)
    finally:
        ledger.close()
    directory = root/'grid-actions'
    directory.mkdir(exist_ok=True)
    path = directory/'plan.json'
    if path.exists() and json.loads(path.read_text())!=work:
        raise ValueError('Changed intervention plan')
    write_record(path,work)
    fields = sorted({f for p in work if 'overlap' in p['questions']
                     for fs in p['folds'].values() for f in fs})
    with progress(root,'grid-prepare','Extracting overlapping encoder cores',len(fields)) as update:
        models = {}
        for i,field in enumerate(fields):
            image = _read_array(Path(config['data_root']),MARKED[field]['image'],tuple(MANIFEST['shape_yx']))
            update(i,field)
            grid_features.features(config,root/'grid'/'features',image,models,stride=CORE//2,
                                   update=lambda j,n:update(i,f'{field}, tile {j} of {n}'))
