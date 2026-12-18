"""Score locked equal-area alternatives on a clean field before opening contacts."""
import numpy as np

from nomad_harness.data import MARKED
from nomad_harness.five_trial import GRIDS
from . import curved_routes, directional_gaps as seals, route_coefficients as model, route_features


def contests(pool,mask):
    """Recover traversal from the endpoints, never search or adjust a bend.

    Reconcile every newly covered pixel with the archived mask. Both competitors
    have the same total number of new pixels. Their common pixels are removed
    from both profiles before averaging the two exclusive interiors.
    """
    seals._verify(pool)
    if (mask.dtype!=np.bool_ or list(mask.shape)!=pool['shape'] or seals._hash(mask)!=pool['mask_sha256']):
        raise ValueError('Different late mask for locked contests')
    tips = np.asarray(pool['tips'],dtype=np.int64)
    for pair in pool['pairs']:
        i,j = pair['ends']
        for trial in pair['trials']:
            if trial['reason']:
                continue
            record = dict(ends=[i,j],sag_pixels=trial['sag_pixels'],reason=None,differences=[])
            paths = curved_routes._mirror(tips[i],tips[j],trial['sag_pixels'])
            shared = set(trial['added'][0]).intersection(trial['added'][1])
            if trial['shared']!=len(shared):
                raise ValueError('Different shared pixels')
            if not trial['counts'][0]==trial['counts'][1]>len(shared):
                record['reason'] = 'unequal or empty exclusive areas'
                yield record,None
                continue
            parts = []
            for path,expected in zip(paths,trial['added'],strict=True):
                ids = np.ravel_multi_index(path.T,mask.shape)
                added = ids[~mask[tuple(path.T)]]
                if added.tolist()!=expected or len(added)!=trial['counts'][0] or len(set(ids))!=len(ids):
                    raise ValueError('Frozen traversal differs from recorded new pixels')
                index = np.flatnonzero(np.isin(ids,added)&~np.isin(ids,list(shared)))
                if not len(index) or index[0]==0 or index[-1]==len(path)-1:
                    record['reason'] = 'missing two-sided traversal'
                    break
                parts.append((path[index],path[index+1]-path[index-1]))
            yield record,None if record['reason'] else parts


def _differences(observations,splits,models,identity,field):
    """Use the same full-field donor map for all occurrences on both grids."""
    offsets = np.cumsum([0,*splits])
    def means(values):
        groups = np.add.reduceat(values,offsets[:-1])/splits
        return groups[::2]-groups[1::2]
    c,a = means(observations.contrast),means(observations.alignment)
    valid = np.logical_and.reduceat(observations.valid,offsets[:-1]).reshape(-1,2).all(axis=1)
    coefs = {m['arm']:m['coefficients'] for m in models}
    if list(coefs)!=list(model.ARMS):
        raise ValueError('Incomplete arm reservation')
    def combined(arm,axis):
        x,y = coefs[arm]
        return c*x+axis*y
    output = [c*coefs['contrast'][0],combined('native',a)]
    permutations = []
    for rep in range(route_features.REPS):
        column,diagnostics = observations.permuted(identity,field,rep)
        permutations.append(diagnostics)
        output.append(combined(model.ARMS[rep+2],means(column)))
    scores = np.column_stack(output)
    if not np.isfinite(scores[valid]).all():
        raise ValueError('Incomplete scores on a valid native profile')
    return valid,scores,permutations


def score(image,pitch,identity,field,fit,pools,masks):
    """A scoring call has no drawing, other fold, manual path or evaluation argument."""
    fold = MARKED[field]['group']
    if (fit['fold']!=fold or sorted(fit['inputs'])!=model.sources(fold)
            or set(pools)!=set(GRIDS) or set(masks)!=set(GRIDS)):
        raise ValueError('Model cannot score this field')
    prepared = route_features.prepare(image,pitch)
    rows,usable,points,tangents,splits = {},[],[],[],[]
    for grid in GRIDS:
        p = pools[grid]
        if ((p['field'],p['fold'],p['grid'],p['role'])!=(field,fold,grid,'evaluation')
                or prepared.field!=field or prepared.image_sha256!=p['image_sha256'] or p['pitch_nm']!=pitch):
            raise ValueError('Incorrect native route or acquisition')
        rows[grid] = []
        for record,parts in contests(p,masks[grid]):
            rows[grid].append(record)
            if parts is None:
                continue
            if fit['missing']:
                record['reason'] = 'missing training region'
                continue
            for pixels,directions in parts:
                points.append(pixels)
                tangents.append(directions)
                splits.append(len(pixels))
            usable.append(record)
        if len(rows[grid])!=p['competing']:
            raise ValueError('Lost a competing pair during traversal')
    diagnostic = []
    if usable:
        profiles = route_features.sample(prepared,np.vstack(points),np.vstack(tangents))
        valid,scores,diagnostic = _differences(profiles,splits,fit['models'],identity,field)
        for row,ok,values in zip(usable,valid,scores,strict=True):
            if ok:
                row['differences'] = values.tolist()
            else:
                row['reason'] = 'clipped profile or undefined tangent'
    packets = {g:seals._seal(dict(field=field,fold=fold,grid=g,geometry=pools[g]['receipt'],rows=rows[g]))
               for g in GRIDS}
    return packets,diagnostic
