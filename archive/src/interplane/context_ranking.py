"""Rank identical W opportunities without receiving a mask or an uncensored pixel."""
from itertools import groupby

import numpy as np
from scipy import ndimage as ndi


ARMS = ('w','middle','final','late')


def key(site):
    return str(site['y'])+'-'+str(site['x'])


def strength(scores,site,record):
    req = record['request']
    stations = np.asarray(req['stations'])
    rows = np.asarray(site['rows'])
    chosen = np.asarray(site['stations'])
    visible = rows[chosen]
    if (not np.isin(rows[abs(stations)<=20],record['footprint']['withheld']).all()
            or np.isin(visible,record['footprint']['withheld']).any()
            or len(np.unique(visible))!=len(visible)
            or (abs(stations[chosen])<50).any() or (abs(stations[chosen])>req['extent']).any()):
        raise ValueError('The proposed context overlaps a target or repeats a native row')
    sides = [scores[visible[sign*stations[chosen]>0]].mean(0) for sign in (-1,1)]
    x = site['x']
    value = ndi.gaussian_filter1d(np.minimum(*sides),15/req['pitch'][0])[x]
    if not np.isfinite(value):
        raise ValueError('Nonfinite context evidence')
    return dict(flanks=[float(s[x]) for s in sides],strength=float(value))


def order(sites,values,limit):
    def score(site):
        return values[key(site)]['strength']
    ranked = sorted(sites,key=lambda s:(-score(s),s['y'],s['x']))
    if not 0<limit<=len(ranked) or len(set(map(key,ranked)))!=len(sites):
        raise ValueError('Missing or repeated opportunity')
    keys = list(map(key,ranked))
    cutoff = score(ranked[limit-1])
    ties = [list(map(key,block)) for _,block in groupby(ranked,score)]
    return dict(selected=keys[:limit],order=keys,cutoff=cutoff,
                above=[key(s) for s in ranked if score(s)>cutoff],
                at=[key(s) for s in ranked if score(s)==cutoff],
                ties=[block for block in ties if len(block)>1])


def rank(sites,record,maps):
    n = record['footprint']['selected']
    if (sites[:n]!=record['sites'] or len(sites)!=record['footprint']['eligible']
            or set(maps)!=set(ARMS) or not np.array_equal((maps['middle']+maps['final'])/2,maps['late'])):
        raise ValueError('The shared opportunity pool or depth combination changed')
    rankings = {}
    for arm in ARMS:
        a = maps[arm]
        if a.dtype!=np.float32 or list(a.shape)!=record['request']['shape'] or not np.isfinite(a).all():
            raise ValueError('Expected a complete native score field')
        values = {key(s):strength(a,s,record) for s in sites}
        rankings[arm] = dict(order(sites,values,n),scores=values)
    w = rankings['w']
    if w['order']!=list(map(key,sites)) or any(w['scores'][key(s)]['strength']!=s['strength'] for s in sites):
        raise ValueError('The W ranking or its flank scores failed to reproduce')
    return rankings
