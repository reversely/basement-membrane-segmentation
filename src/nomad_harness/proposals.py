"""Label-free review positions and deterministic suppression."""
from collections import Counter

import numpy as np
from scipy import ndimage as ndi

from .evidence import area_cutoff, contrast, profile_fits, tangent_normal
from .geometry import chains, thin


def ordered(pool, mode):
    if mode not in ('contrast','score','diverse'):
        raise ValueError('Unknown review order')
    def key(item):
        return (-item['score'],*item['point']) if mode=='score' else (
            item['contrast'],-item['score'],*item['point'])
    ranked = sorted(pool,key=key)
    if mode=='diverse':
        first, rest, seen = [], [], set()
        for item in ranked:
            (rest if item['chain'] in seen else first).append(item)
            seen.add(item['chain'])
        return first+rest
    return ranked


def suppress(pool, mode, pitch, count=20):
    accepted = []
    for item in ordered(pool,mode):
        point = np.asarray(item['point'])
        if all(np.linalg.norm(point-other['point'])*pitch>500 for other in accepted):
            accepted.append(item)
            if len(accepted)==count:
                break
    return accepted


def sites_on_path(path, pitch):
    distances = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1)*pitch)]
    grid = np.arange(int(np.floor(distances[-1]/100))+1)*100
    return np.stack([np.interp(grid,distances,axis) for axis in path.T],axis=1)


def tensor_components(image, pitch):
    """Native row/column gradient tensor with physical derivative and integration scales."""
    image = image.astype(np.float64)
    row, col = (ndi.gaussian_filter(image,20/pitch,order=o,mode='reflect')
                for o in ((1,0),(0,1)))
    return tuple(ndi.gaussian_filter(x,100/pitch,mode='reflect')
                 for x in (row*row,row*col,col*col))


def tensor_normal(components, point):
    rr, rc, cc = (ndi.map_coordinates(x,point[:,None],order=1,mode='reflect')[0]
                  for x in components)
    values, vectors = np.linalg.eigh([[rr,rc],[rc,cc]])
    if values[0]==values[1]:
        return None
    # The smaller eigenvector follows the tissue. The orthogonal one is the normal.
    normal = vectors[:,1]
    return -normal if tuple(normal)<(0.,0.) else normal


def propose(image,score,pitch,placement=None, *, recover_tangents=False):
    if image.shape!=score.shape or not np.isfinite(score).all() or pitch<=0:
        raise ValueError('Invalid review input')
    placement = score if placement is None else placement
    if placement.shape!=score.shape or not np.isfinite(placement).all():
        raise ValueError('Invalid placement')
    cutoff,_ = area_cutoff(score,.02)
    smooth = ndi.gaussian_filter(image.astype(np.float64),10/pitch,mode='reflect')
    excluded = Counter()
    points, normals, identifiers = [], [], []
    tensor = None
    recovered = set()
    for chain,path in enumerate(chains(thin(score>cutoff))):
        previous = len(points)
        for position,point in enumerate(sites_on_path(path,pitch)):
            normal = tangent_normal(path,point,pitch)
            if (recover_tangents and normal is None and
                    np.count_nonzero(np.linalg.norm(path-point,axis=1)*pitch <= 175)<7):
                if tensor is None:
                    tensor = tensor_components(image,pitch)
                normal = tensor_normal(tensor,point)
                if normal is None:
                    excluded['tied_tensor']+=1
                else:
                    recovered.add((chain,position))
            if normal is None:
                excluded['tangent']+=1
            elif not profile_fits(point,normal,pitch,image.shape):
                excluded['boundary']+=1
            else:
                points.append(point)
                normals.append(normal)
                identifiers.append((chain,position))
        if len(points)==previous:
            excluded['chains_without_eligible_position']+=1
    pool = []
    if points:
        points,normals = np.array(points),np.array(normals)
        r = int(np.floor(100/pitch))
        offsets = np.arange(-r,r+1)
        samples = points[:,None,:]+normals[:,None,:]*offsets[None,:,None]
        def sample(array):
            return ndi.map_coordinates(array,samples.reshape(-1,2).T,order=1,
                                       output=np.float64).reshape(len(points),-1)
        values = sample(score)
        placements = values if placement is score else sample(placement)
        for i,(chain,position) in enumerate(identifiers):
            valid = np.flatnonzero(values[i]>cutoff)
            if not len(valid):
                excluded['no_admitted_sample']+=1
                continue
            index = min(valid,key=lambda j:(-placements[i,j],abs(offsets[j]),*samples[i,j]))
            p,n = samples[i,index], normals[i]
            pool.append(dict(chain=chain, position=position, point=p.tolist(), normal=n.tolist(),
                             score=float(values[i,index]), flanks=[(p-n*100/pitch).tolist(),(p+n*100/pitch).tolist()]))
            if (chain,position) in recovered:
                pool[-1]['orientation']='image_tensor'
        if pool:
            contrasts = contrast(smooth,[v['point'] for v in pool],[v['normal'] for v in pool],pitch)
            for record,value in zip(pool,contrasts):
                record['contrast'] = float(value)
    return dict(excluded=dict(excluded),pool=pool,
                worklists={mode:suppress(pool,mode,pitch) for mode in ('contrast','score','diverse')})
