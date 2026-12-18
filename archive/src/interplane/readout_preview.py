"""Trace one requested binary mask to its native evaluation and original calibration."""
import numpy as np

from nomad_harness import image_progress as images
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import digest, sha256, slug


def case(d,r,label):
    if d['operator']==images.SPATIAL:
        from .spatial_assessment import ARMS, CONTROLS, PRIMARY
        from .spatial_design import MAIN as BRANCH
    elif d['operator']==images.CENTERING:
        from .field_centering import ARMS, CONTROLS, PRIMARY
        from .field_design import BRANCH
    else:
        raise PermissionError('Unsupported field experiment')
    if (d['branch']!=BRANCH or d['search']!='all' or d['arms']!=list(ARMS) or d['primary']!=PRIMARY
            or d['controls']!=list(CONTROLS) or d['grids']!=list(GRIDS)
            or r['candidate']!=key(PRIMARY,'overlap') or r['control']!='overlap-late'
            or r['reference']!='overlap-archive' or set(r['training'])!=set(GROUPS)
            or label not in {key(a,b) for b in GRIDS for a in ARMS}
            or r['barrier']!=digest(r['predictions']) or any(set(r[k])!=set(MARKED)
                    for k in ('fields','evaluations','predictions'))):
        raise PermissionError('Only a complete registered native readout may be inspected')
    return label,r


def fields(d,r,label):
    grid,arm = label.split('-')
    scores = {}
    for f,summary in r['fields'].items():
        g = MARKED[f]['group']
        row = r['evaluations'][f][grid]
        policies = r['training'][g]['policies'][grid]
        threshold = policies[arm]['threshold']
        if (row['field']!=f or row['fold']!=g or row['grid']!=grid or not np.isfinite(threshold)
                or row['receipt']!=digest({k:v for k,v in row.items() if k!='receipt'})
                or not row['policies']==summary['policies'][grid]==policies
                or not row['thresholds'][label]==summary['thresholds'][label]==threshold
                or summary['metrics'][label]['whole']!=row['scores'][label]['whole']
                or summary['extra'][label]!=row['extra'][label]
                or row['products']!=r['predictions'][f]['products'][grid]):
            raise ValueError('Readout metrics, products or training cutoff changed')
        if d['operator']==images.SPATIAL:
            if (row['matched']!=summary['matched'][grid]
                    or row['matched'][arm]['threshold']!=policies[arm]['matched']['threshold']
                    or not np.isfinite(row['matched'][arm]['threshold'])):
                raise ValueError('Changed training recall match')
        elif (row['audit']!=summary['audit'][grid] or
              row['audit'][arm]['rounding']['stored_cutoff']!=threshold):
            raise ValueError('Changed field transformation')
        scores[f] = row['scores'][label]['whole']
    return scores


def verify(project,name,root,d,r,identity,f,label,receipt,directory):
    """The fold paid for by the rehearsal must use that rehearsal's actual job ledger."""
    grid,arm = label.split('-')
    fold = MARKED[f]['group']
    prediction,row = r['predictions'][f],r['evaluations'][f][grid]
    trained = r['training'][fold]
    job = f+'-'+grid
    evaluated,_,_ = images._receipt(root,d,identity,f,job,'evaluate',images.score_rows(root,identity,'evaluate'))
    product = row['products'][arm]
    if (name!=d['proposal'] or prediction['field']!=f or prediction['fold']!=fold
            or prediction['parents']!=trained['parents'] or prediction['training']!=digest(trained)
            or receipt['result']!=prediction or row['products']!=prediction['products'][grid]
            or product['map']!=receipt['products'][label+'.npy']
            or product['proposals']!=receipt['products'][label+'.proposals.json']
            or (directory/(label+'.npy')).resolve(strict=True)!=directory/(label+'.npy')
            or evaluated['result']!=dict(barrier=r['barrier'],measurement=row)
            or evaluated['products']['details.json.gz']!=row['assessment']['details']):
        raise ValueError('Held field differs from the signed readout or evaluation receipt')
    spatial = d['operator']==images.SPATIAL
    source_root,source_design,source_id = root,d,identity
    if spatial and fold==d['fold']:
        p = d['pilot']
        source_root,reg,record,source_id = images._release(project,slug(p['trial']))
        source_design = reg['design']
        if (source_id!=p['registration'] or record['result_digest']!=p['result']
                or source_design['operator']!='spatial-cost' or source_design['fold']!=fold
                or record['results']['training'][fold]!=trained):
            raise ValueError('First-fold calibration does not come from the registered cost trial')

    def read_job(phase,method):
        jobs = images.score_rows(source_root,source_id,phase)
        return images._fold_receipt(source_root,source_design,source_id,fold,method,phase,jobs)

    calibration,_,_ = read_job('calibrate',label)
    policy = trained['policies'][grid][arm]
    train = {other for other,meta in MARKED.items() if meta['group']!=fold}
    if (set(policy['logits'])!=train or calibration['result']!=policy or row['policies'][arm]!=policy
            or policy['threshold']!=row['thresholds'][label]):
        raise ValueError('Different training fields, held cutoff or policy')
    if spatial:
        from .spatial_fit import ARMS as learned
        if arm in learned:
            fit,_,location = read_job('fit',arm)
            state = location/'state.npz'
            if (fit['result']!=trained['fits'][arm] or state.resolve(strict=True)!=state
                    or not sha256(state)==fit['products']['state.npz']==fit['result']['fitted_state_hash']):
                raise ValueError('The learned state differs from its training receipt')
