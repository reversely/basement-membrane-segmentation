"""Blinded spatial dependence of the registered unequal route contests.

Within one field and grid, any common tip, added pixel or touched bounded
omission span joins two contests. The mass unit is one unequal contest.
Concentration is descriptive and confers no independence or scoring authority.
"""
from collections import Counter, defaultdict
from pathlib import Path

from nomad_harness import data, matrix_trial
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, digest, read, slug
from . import (curved_routes, denominator_study, directional_gaps as seals,
               evidence_design, internal_gaps, route_denominators as gate)


SOURCE = 'curved-route-denominators'


def _public():
    """Only public evidence is needed to authenticate the original denominators."""
    reg,r = evidence_design.parent(SOURCE)
    d = reg['design']
    counts = denominator_study.validate(r)
    if (d['operator']!=denominator_study.OPERATOR or d['proposal']!=SOURCE
            or not counts['eligible'] or counts['missing'] or d['source_trial']!=counts['trial']
            or d['panel']!=counts['registration'] or d['outcome']!=counts['result']
            or d['authority']!=counts['assessment'] or d['barrier']!=counts['barrier']
            or d['replay']!=counts['replay']):
        raise ValueError('Require the exact eligible two-grid denominator panel')
    source = dict(trial=SOURCE,registration=digest(reg),result=digest(r),
                  counts=counts['receipt'],barrier=counts['barrier'])
    return source,counts


def _components(pool,measurement,spans):
    """One owner per resource suffices to close all links, without a pair matrix."""
    # Only equality of side counts is used. No winning side enters the graph.
    unequal = {(*v['ends'],v['sag_pixels']) for v in measurement['contacts']
               if v['hits'][0]!=v['hits'][1]}
    fragments = defaultdict(list)
    for span,sites in spans.items():
        for site in sites:
            fragments[site].append(span)

    parent,tips,pixels,touched = {},{},{},{}
    def root(key):
        while parent[key]!=key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    def link(index,resource,key):
        a,b = root(index.setdefault(resource,key)),root(key)
        # The smallest (tip i, tip j, sag) identifies a component privately.
        if a!=b:
            parent[max(a,b)] = min(a,b)

    if len(set(map(tuple,pool['tips'])))!=len(pool['tips']):
        raise ValueError('Ambiguous tip identities')
    for pair in pool['pairs']:
        for trial in pair['trials']:
            key = (*pair['ends'],trial['sag_pixels'])
            if trial['reason'] or key not in unequal:
                continue
            a,b = trial['counts']
            if a!=b or a<=trial['shared']:
                continue  # Outside the signed valid denominator.
            parent[key] = key
            for tip in pair['ends']:
                link(tips,tip,key)
            # Include shared additions. The two paths are a single contest.
            for path in trial['added']:
                for pixel in path:
                    link(pixels,pixel,key)
                    for span in fragments.get(pixel,()):
                        link(touched,span,key)

    sizes = Counter(root(key) for key in parent)
    order = sorted(sizes,key=lambda key:(-sizes[key],key))
    return dict(sizes=[sizes[key] for key in order],endpoints=len(tips),
                endpoint_pairs=len({key[:2] for key in parent}))


def _summary(rows):
    """Pool field-local components, deleting the first maximum in each field."""
    sizes = sorted((n for row in rows for n in row['sizes']),reverse=True)
    n = sum(sizes)
    squares = sum(v*v for v in sizes)
    largest = max(sizes,default=0)
    retained = [row['sizes'][1:] for row in rows]
    return dict(fields=len(rows),represented_fields=sum(bool(v['sizes']) for v in rows),
                unequal=n,endpoints=sum(row['endpoints'] for row in rows),
                endpoint_pairs=sum(row['endpoint_pairs'] for row in rows),
                components=len(sizes),sizes=sizes,largest=largest,
                largest_share=largest/n if n else None,
                concentration=squares/(n*n) if n else None,
                effective=n*n/squares if n else None,
                residual=sum(map(sum,retained)),residual_components=sum(map(len,retained)),
                residual_fields=sum(map(bool,retained)))


def _assemble(source,counts,rows):
    fields,groups,missing = {},{},[]
    for f,meta in data.MARKED.items():
        fields[f] = {}
        for grid in GRIDS:
            record = rows[f][grid]
            previous = counts['fields'][f][grid]
            sizes = record['sizes']
            pairs,tips = record['endpoint_pairs'],record['endpoints']
            if (not isinstance(sizes,list) or any(type(n) is not int or n<=0 for n in sizes)
                    or sizes!=sorted(sizes,reverse=True) or sum(sizes)!=previous['unequal']
                    or type(pairs) is not int or type(tips) is not int
                    or not len(sizes)<=pairs<=min(previous['unequal'],previous['endpoint_pairs'])
                    or not 2*len(sizes)<=tips<=2*pairs or pairs>tips*(tips-1)//2):
                raise ValueError('Component counts disagree with the signed unequal contests')
            fields[f][grid] = dict(fold=meta['group'],**_summary([record]))
    for fold in sorted(data.GROUPS):
        groups[fold] = {}
        for grid in GRIDS:
            summary = _summary([v[grid] for v in fields.values() if v[grid]['fold']==fold])
            if summary['unequal']!=counts['groups'][fold][grid]['unequal']:
                raise ValueError('Regional denominator changed')
            groups[fold][grid] = summary
            if not summary['residual']:
                missing.append(dict(fold=fold,grid=grid))
    return seals._seal(dict(**source,fields=fields,groups=groups,eligible=not missing,missing=missing))


def measure():
    """Admitted controller only. Reconcile held intervals with their own audited drawing."""
    source,counts = _public()
    prior = matrix_trial.committed(SOURCE,{'measure'})
    job = ('measure','all','contacts')
    if set(prior)!={job} or digest(prior[job][1])!=digest(counts):
        raise ValueError('Changed committed denominator measurement')
    public = gate._public()
    d,r,archive = public['design'],public['release'],public['archive']
    identity = (counts['trial'],counts['registration'],counts['result'])
    geometry = gate._reader(*identity,'predict')
    coverage = gate._reader(*identity,'evaluate')
    omissions = gate._reader(d['inventory'],d['registration'],d['result'],'evaluate',inventory=True)
    config = read(PRIVATE.parent/slug(d['study'])/'config.json')
    rows = {}
    for f,meta in data.MARKED.items():
        held = archive['coverage'][meta['group']]['evaluation'][f]
        reference = internal_gaps.reference(f,Path(config['data_root']))
        rows[f] = {}
        for grid in GRIDS:
            record = r['evaluations'][f][grid]
            frozen = public['replay']['fields'][f][grid]
            pool = geometry(f,grid,r['predictions'][f][grid])
            if (pool['receipt']!=frozen['geometry']
                    or any(pool[k]!=frozen[k] for k in ('score_sha256','mask_sha256','competing'))):
                raise ValueError('Geometry differs from the frozen replay')
            inventory = omissions(f,grid,held)
            gate._omissions(pool,inventory,held[grid],public['proof']['fields'][f][grid],
                            archive['training_barrier'])
            if inventory['drawing_sha256']!=meta['drawing']['sha256_uint8_c_order']:
                raise ValueError('Different original drawing')
            measurement = coverage(f,grid,record)
            if curved_routes.coverage(pool,reference,inventory)!=measurement:
                raise ValueError('Held intervals do not reproduce the sealed coverage')
            check = gate._counts(pool,measurement,record)
            if any(counts['fields'][f][grid][k]!=v for k,v in check.items()):
                raise ValueError('Local contact counts differ from the published panel')
            rows[f][grid] = _components(pool,measurement,curved_routes._hits(reference,inventory))
    return _assemble(source,counts,rows)


def validate(result):
    """Rebuild the public arithmetic and identities. Private link replay is measure()."""
    seals._verify(result)
    source,counts = _public()
    rebuilt = _assemble(source,counts,result['fields'])
    if digest(rebuilt)!=digest(result):
        raise ValueError('Changed dependence evidence or public decision')
    return rebuilt


def evidence(result):
    """Compact blinded investigator view of the signed field and region summaries."""
    checked = validate(result)
    keys = ('unequal','endpoints','endpoint_pairs','components','largest','largest_share',
            'effective','residual','residual_components','residual_fields')
    def compact(table):
        return {name:{grid:{k:row[k] for k in keys} for grid,row in grids.items()}
                for name,grids in table.items()}
    return dict(eligible=checked['eligible'],missing=checked['missing'],
                fields=compact(checked['fields']),groups=compact(checked['groups']))
