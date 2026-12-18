"""Read the signed route history and optionally replay its label-free prediction stage.

Public identity binds the late .npy and its threshold rule to the committed
geometry record. The native-array hashes inside that record require local
replay. Neither operation issues a decision about a ranking experiment.
"""
import gzip
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import numpy as np

from nomad_harness import data, image_progress
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, digest, read, sha256, slug
from . import (directional_gaps as gaps, evidence_design, gap_inventory, route_design,
               route_trial, successor)


TRIAL = 'curved-route-opportunity'


def _deferred(reg,results):
    design = reg['design']
    folder = PROGRAMS/slug(design['cycle'])/route_design.BRANCH
    issued = read(folder/'registration.json')
    interpretation = read(folder/'interpretation.json')
    follow = folder/'followup'
    review = read(follow/'review.json')
    checked = successor.verify(folder,TRIAL,review)
    searches = [read(follow/f'search-{i}.json') for i in (1,2)]
    if (issued['assignment']!=design['assignment'] or issued['registration']!=digest(reg)
            or interpretation['response_digest']!=digest(interpretation['hypotheses'])
            or interpretation['packet']!=digest(route_trial.evidence(results))
            or review['searches']!=list(map(digest,searches))
            or read(follow/'queries.json')!=[s['query'] for s in searches]
            or checked['decision']!='defer' or checked['turn']==review['turn']):
        raise ValueError('Changed route census, interpretation, review or independent input check')
    items = [x for x in checked['classification']['inputs'] if x['origin']=='unknown']
    scope = dict(change='Source of the matched pairs and their endpoints',
                 control='Identity of the candidate geometry available to every arm',
                 prerequisites='Frozen library only. Scoring, orientation, strata and missing-data rules remain separate.')
    if (sorted(x['section'] for x in items)!=sorted(scope)
            or any(x['origin'] not in ('acquired','derived','unknown') for x in checked['classification']['inputs'])
            or any(word not in next(x['evidence'] for x in items if x['section']==section)
                   for section,word in [('change','curved pairs'),('control','candidate geometry'),
                                        ('prerequisites','library')])):
        raise ValueError('This audit covers only the three recorded library provenance questions')
    return dict(review=digest(review),inputs=digest(checked),decision=checked['decision'],
                unknown=[dict(x,scope=scope[x['section']]) for x in items])


def verify():
    """Recover portable identities using only versioned records, source and manifest."""
    reg,r = evidence_design.parent(TRIAL)
    rebuilt,late = route_trial.setup(TRIAL)
    if rebuilt!=reg:
        raise ValueError('Changed geometry code, registered inputs or protocol')
    decision = _deferred(reg,r)
    d = reg['design']
    parent,previous = evidence_design.parent(d['source_trial'])
    panel,_ = evidence_design.parent(parent['design']['source_trial'])
    _,archive = evidence_design.parent(d['inventory'])
    routing = gap_inventory.routing(panel,late)
    if (routing!=archive['routing'] or previous['barrier']!=digest(previous['predictions'])
            or reg['manifest']!=digest(data.MANIFEST) or set(reg['inputs'])!=set(data.MARKED)):
        raise ValueError('Changed parent partitions, trained heads, late source or acquisition manifest')
    folds = {}
    for g,partition in panel['inputs'].items():
        model = routing['folds'][g]
        folds[g] = dict(train=partition['train'],test=partition['test'],states=model['states'],
                        calibration=model['calibration'],coordinates=model['coordinates'])
    fields = {}
    for f,meta in data.MARKED.items():
        g,image = meta['group'],meta['image']
        src = previous['predictions'][f]
        calibration = late['calibration'][g]['late']
        if ((src['field'],src['fold'])!=(f,g) or set(reg['inputs'][f])!=set(GRIDS)
                or f not in folds[g]['test'] or f in folds[g]['train']
                or image['axis_i_step_nm']!=image['axis_j_step_nm']):
            raise ValueError('Different held field or calibration')
        fields[f] = {}
        for grid in GRIDS:
            entry = reg['inputs'][f][grid]
            packet = r['predictions'][f][grid]
            measured = r['evaluations'][f][grid]
            label = grid+'-late'
            prior = previous['evaluations'][f][grid]
            whole = prior['scores'][label]['whole']
            product = src['products'][grid]['late']['map']
            threshold = calibration['thresholds'][grid]
            if (digest(entry)!=packet['input'] or entry['inventory']!=packet['inventory']
                    or measured['result']!=d['result'] or entry['map']!=product
                    or entry['pitch_nm']!=image['axis_i_step_nm'] or entry['threshold']!=threshold
                    or prior['thresholds'][label]!=threshold or prior['calibration']['late']['training']
                    !=calibration['training'][grid] or late['fields'][f]['metrics'][label]['whole']!=whole
                    or not all(re.fullmatch('[0-9a-f]{64}',v) for v in
                               (product,packet['geometry'],packet['sha256'],entry['inventory'],src['prior']))):
                raise ValueError('Changed native prediction, cutoff, geometry or evaluation evidence')
            fields[f][grid] = dict(fold=g,image=image['sha256_uint8_c_order'],pitch_nm=entry['pitch_nm'],
                state=calibration['fitted_state_hash'],map=product,threshold=threshold,
                mask=dict(rule='score >= threshold',predicted=whole['predicted']),
                prediction=src['prior'],input=packet['input'],inventory=packet['inventory'],
                geometry=packet['geometry'],sha256=packet['sha256'],tips=measured['tips'],
                competing=packet['competing'])
    return gaps._seal(dict(trial=TRIAL,registration=digest(reg),result=digest(r),**decision,
        manifest=reg['manifest'],barrier=r['barrier'],folds=folds,fields=fields,
        source=dict(trial=d['source_trial'],registration=d['panel'],result=d['outcome']),
        late=dict(trial=routing['trial'],registration=routing['registration'],result=routing['outcome'])))


def _predictions(name,registration,result):
    root,reg,record,identity = image_progress._release(data.ROOT,name)
    if identity!=registration or record['result_digest']!=result:
        raise ValueError('Changed prediction release')
    jobs = image_progress.score_rows(root,identity)

    def fetch(field,method):
        receipt,_,path = image_progress._receipt(root,reg['design'],identity,field,method,'predict',jobs)
        if path.resolve(strict=True)!=path:
            raise ValueError('Redirected prediction archive')
        return receipt,path
    return reg,record['results'],fetch


def replay():
    """Recompute the complete locked geometry in temporary storage. Read no drawing pixels."""
    proof = verify()
    reg,released,geometry = _predictions(TRIAL,proof['registration'],proof['result'])
    parent,previous,maps = _predictions(proof['source']['trial'],proof['source']['registration'],
                                       proof['source']['result'])
    _,_,late = _predictions(proof['late']['trial'],proof['late']['registration'],proof['late']['result'])
    base = Path(read(PRIVATE.parent/slug(parent['design']['study'])/'config.json')['data_root'])
    fields,packets = {},{}
    for f,meta in data.MARKED.items():
        data._read_array(base,meta['image'],tuple(data.MANIFEST['shape_yx']))
        receipt,path = maps(f,f)
        original,old = late(f,'late-'+f)
        if receipt['result']!=previous['predictions'][f] or digest(original)!=receipt['result']['prior']:
            raise ValueError('Changed original prediction receipt')
        archive = {('predict',meta['group'],f):(path,receipt['result'])}
        fields[f],packets[f] = {},{}
        for grid,expected in proof['fields'][f].items():
            frozen = old/(grid+'.npy')
            score = path/(grid+'-late.npy')
            sealed,directory = geometry(f,f+'-'+grid)
            retained = directory/'record.json.gz'
            if (any(p.is_symlink() for p in (score,frozen,retained))
                    or original['products'][frozen.name]!=sha256(frozen)
                    or original['result']['thresholds'][grid]!=expected['threshold']
                    or original['result']['fitted_state_hash']!=expected['state']
                    or receipt['products'][score.name]!=expected['map']
                    or sealed['products']!={retained.name:expected['sha256']}
                    or sha256(retained)!=expected['sha256']):
                raise ValueError('Changed archived product or training cutoff')
            with TemporaryDirectory() as tmp:
                generated = route_trial.predict(reg['inputs'][f][grid],archive,Path(tmp))
                if (generated!=sealed['result'] or generated!=released['predictions'][f][grid]
                        or (Path(tmp)/retained.name).read_bytes()!=retained.read_bytes()):
                    raise ValueError('Reconstructed geometry differs from the pre-reveal packet')
            packets[f][grid] = generated
            pool = json.loads(gzip.decompress(retained.read_bytes()))
            gaps._verify(pool)
            logits = np.load(score,mmap_mode='r',allow_pickle=False)
            mask = logits>=expected['threshold']
            if (pool['receipt']!=expected['geometry'] or pool['image_sha256']!=expected['image']
                    or pool['score_sha256']!=gaps._hash(logits) or pool['mask_sha256']!=gaps._hash(mask)
                    or int(mask.sum())!=expected['mask']['predicted'] or len(pool['tips'])!=expected['tips']
                    or pool['score_sha256']!=gaps._hash(np.load(frozen,mmap_mode='r',allow_pickle=False))):
                raise ValueError('Changed raw native logits, mask or endpoint identity')
            fields[f][grid] = dict(score_sha256=pool['score_sha256'],mask_sha256=pool['mask_sha256'],
                geometry=generated['geometry'],sha256=generated['sha256'],tips=len(pool['tips']),
                competing=pool['competing'])
    if digest(packets)!=proof['barrier']:
        raise ValueError('Prediction barrier did not reproduce')
    return gaps._seal(dict(verification=proof['receipt'],barrier=digest(packets),
                           packets=sum(map(len,packets.values())),fields=fields))
