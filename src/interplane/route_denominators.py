"""Blinded route denominators. Only the admitted measurement reads sparse records."""
from collections import Counter
import gzip
from hashlib import sha256
import json

from nomad_harness import data, matrix_trial
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import digest, files, read
from . import directional_gaps as seals, evidence_design, route_review, route_trial


CLASSES = ('zero_zero','tied_positive','unequal','invalid')
COUNTS = (*CLASSES,'endpoint_pairs')


def _public():
    """Authenticate the independent replay and both complete public parent panels."""
    root = PROGRAMS/route_review.KIND
    assessment = route_review.require(root)
    check = read(root/'check.json')
    proof,replay = check['evidence']['proof'],check['replay']
    reg,r = evidence_design.parent(proof['trial'])
    d = reg['design']
    original,archive = evidence_design.parent(d['inventory'])
    route_trial.validate(r)
    if (digest(reg)!=proof['registration'] or digest(r)!=proof['result']
            or r['barrier']!=proof['barrier'] or digest(original)!=d['registration']
            or digest(archive)!=d['result'] or not archive['confirmed'] or archive['missing']):
        raise ValueError('Different frozen geometry or incomplete held omission release')
    for f,meta in data.MARKED.items():
        for grid in GRIDS:
            row = r['evaluations'][f][grid]
            inv = archive['coverage'][meta['group']]['evaluation'][f][grid]
            if (row['result']!=d['result'] or row['inventory']!=inv['receipt']
                    or row['missed']!=inv['counts'] or row['spans']!=inv['distinct_bounded_spans']
                    or inv['product']!=f+'-'+grid+'.json.gz'):
                raise ValueError('Coverage does not refer to the released held omissions')
    return dict(proof=proof,replay=replay,assessment=assessment,design=d,release=r,archive=archive)


def _assemble(public,counts):
    proof,r = public['proof'],public['release']
    fields,groups,missing = {},{},[]
    for f,meta in data.MARKED.items():
        fold = meta['group']
        fields[f] = {}
        for grid in GRIDS:
            row = r['evaluations'][f][grid]
            p = r['predictions'][f][grid]
            inv = public['archive']['coverage'][fold]['evaluation'][f][grid]
            c = {k:counts[f][grid][k] for k in COUNTS}
            n = row['competing']
            if (any(type(v) is not int or v<0 for v in c.values())
                    or sum(c[k] for k in CLASSES)!=n
                    or not int(n>0)<=c['endpoint_pairs']<=min(n,row['nearby'])
                    or (not row['differential_sites'] and c['unequal'])
                    or (not row['reached_sites'] and (c['unequal'] or c['tied_positive']))
                    or (row['reached_sites'] and c['zero_zero']==n)):
                raise ValueError('Inconsistent blinded contest denominators')
            fields[f][grid] = dict(fold=fold,geometry=p['geometry'],geometry_sha256=p['sha256'],
                inventory=inv['receipt'],inventory_sha256=inv['sha256'],measurement=row['measurement'],
                coverage_sha256=row['sha256'],competing=n,represented_fields=int(c['unequal']>0),**c)
    for fold in sorted(data.GROUPS):
        groups[fold] = {}
        for grid in GRIDS:
            rows = [v[grid] for v in fields.values() if v[grid]['fold']==fold]
            totals = {k:sum(v[k] for v in rows) for k in (*COUNTS,'competing','represented_fields')}
            groups[fold][grid] = dict(fields=len(rows),**totals)
            if not totals['unequal']:
                missing.append(dict(fold=fold,grid=grid))
    return seals._seal(dict(trial=proof['trial'],registration=proof['registration'],result=proof['result'],
        barrier=proof['barrier'],verification=proof['receipt'],replay=public['replay']['receipt'],
        assessment=public['assessment'],fields=fields,groups=groups,eligible=not missing,missing=missing))


def validate(result):
    """Rebuild public identities and totals. Field counts require the signed measurement."""
    seals._verify(result)
    rebuilt = _assemble(_public(),result['fields'])
    if digest(result)!=digest(rebuilt):
        raise ValueError('Changed denominator binding, public schema or decision')
    return rebuilt


def _reader(name,identity,outcome,phase,*,inventory=False):
    """Bind each local product to its unique completed job and published digest."""
    registration,results = evidence_design.parent(name)
    jobs = matrix_trial.committed(name,{phase})
    expected = {(phase,meta['group'],f+suffix) for f,meta in data.MARKED.items()
                for suffix in ([''] if inventory else ['-'+g for g in GRIDS])}
    if digest(registration)!=identity or digest(results)!=outcome or set(jobs)!=expected:
        raise ValueError('Incomplete or different local job panel')

    def load(f,grid,packet):
        method = f if inventory else f+'-'+grid
        folder,receipt = jobs[phase,data.MARKED[f]['group'],method]
        if inventory:
            products = {v['product']:v['sha256'] for v in packet.values()}
            filename = packet[grid]['product']
        else:
            filename = 'record.json.gz'
            products = {filename:packet['sha256']}
        path = folder/filename
        if receipt!=packet or files(folder)!=products or path.resolve(strict=True)!=path:
            raise ValueError('Unverified route or inventory product')
        blob = path.read_bytes()
        if sha256(blob).hexdigest()!=products[filename]:
            raise ValueError('Changed compressed record')
        row = json.loads(gzip.decompress(blob))
        seals._verify(row)
        if (row['field'],row['grid'],row['fold'],row['role'])!=(f,grid,data.MARKED[f]['group'],'evaluation'):
            raise ValueError('Wrong field, grid or role')
        return row
    return load


def _omissions(pool,inventory,record,proof,barrier):
    source = inventory['source']
    if (any(inventory[k]!=v for k,v in record.items() if k not in ('sha256','product'))
            or any(pool[k]!=inventory[k] for k in ('shape','threshold','pitch_nm','image_sha256',
                                                    'mask_sha256','score_sha256'))
            or source['state']!=proof['state'] or source['prediction']!=proof['prediction']
            or source['training_barrier']!=barrier or inventory['chain_count']!=len(inventory['chains'])):
        raise ValueError('Held omission source changed')
    counts,internal = Counter(),set()
    for chain in inventory['chains']:
        for span in chain['spans']:
            counts[span['kind']]+=1
            if span['kind']=='internal':
                internal.add(span['span_id'])
    if counts!=Counter(record['counts']) or len(internal)!=record['distinct_bounded_spans']:
        raise ValueError('Bounded span counts disagree with the released inventory')


def _counts(pool,measurement,row):
    """Zero/zero is implicit only in a complete, authenticated sparse measurement."""
    compact = {k:v for k,v in measurement.items() if k not in ('receipt','contacts')}
    if (seals._seal(dict(**compact,barrier=row['barrier'],result=row['result'],
                         sha256=row['sha256'],measurement=measurement['receipt']))!=row
            or row['nearby']!=len(pool['pairs']) or row['tips']!=len(pool['tips'])
            or any(row[k]!=pool[k] for k in ('rejected','outside','competing'))):
        raise ValueError('Incomplete or mismatched coverage')
    contests,budgets,pixels,ends = {},Counter(),set(),set()
    for pair in pool['pairs']:
        i,j = pair['ends']
        if not 0<=i<j<row['tips'] or (i,j) in ends:
            raise ValueError('Ambiguous endpoints')
        ends.add((i,j))
        for trial in pair['trials']:
            if trial['reason']:
                continue
            key = (i,j,trial['sag_pixels'])
            left,right = map(set,trial['added'])
            a,b,shared = len(left),len(right),len(left&right)
            if (key in contests or key[2]<=0 or [a,b]!=trial['counts'] or shared!=trial['shared']
                    or [len(v) for v in trial['added']]!=[a,b]):
                raise ValueError('Ambiguous geometry or changed pixel budget')
            contests[key] = (a,b,shared)
            budgets[str(a)]+=1
            pixels.update(left,right)
    if (len(contests)!=row['competing'] or dict(budgets)!=row['budgets']
            or len(pixels)!=row['unique_pixels']):
        raise ValueError('Incomplete set of accepted contests')
    contacts = {}
    for item in measurement['contacts']:
        key = (*item['ends'],item['sag_pixels'])
        if key not in contests or key in contacts:
            raise ValueError('Contact has no unique accepted geometry')
        a,b,shared = contests[key]
        x,y = item['hits']
        d = item['different']
        common,remainder = divmod(x+y-d,2)
        if (any(type(v) is not int or v<0 for v in (x,y,d)) or not x+y or remainder
                or not 0<=common<=min(x,y,shared) or x-common>a-shared or y-common>b-shared
                or x+y-common>row['reached_sites'] or d>row['differential_sites']):
            raise ValueError('Contact inconsistent with accepted geometry or reached sites')
        contacts[key] = (x,y,d)
    if (sum(x+y for x,y,_ in contacts.values())<row['reached_sites']
            or sum(d for _,_,d in contacts.values())<row['differential_sites']):
        raise ValueError('Sparse contact evidence cannot cover the reported sites')
    counts = Counter()
    for key,(a,b,shared) in contests.items():
        if a!=b or shared==a:
            counts['invalid']+=1
        elif key not in contacts:
            counts['zero_zero']+=1
        else:
            x,y,_ = contacts[key]
            counts['tied_positive' if x==y else 'unequal']+=1
    return dict(endpoint_pairs=len({k[:2] for k in contests}),**{k:counts[k] for k in CLASSES})


def measure():
    """Controller-only measurement after admission. Never open a native image or drawing."""
    public = _public()
    proof,d,r,archive = (public[k] for k in ('proof','design','release','archive'))
    source = (proof['trial'],proof['registration'],proof['result'])
    geometry = _reader(*source,'predict')
    pools = {}
    for f,rows in r['predictions'].items():
        for grid,packet in rows.items():
            pool = geometry(f,grid,packet)
            frozen = public['replay']['fields'][f][grid]
            if (pool['receipt']!=packet['geometry']
                    or any(pool[k]!=frozen[k] for k in ('score_sha256','mask_sha256','competing'))):
                raise ValueError('Geometry differs from pre-reveal replay')
            pools[f,grid] = pool
    coverage = _reader(*source,'evaluate')
    omissions = _reader(d['inventory'],d['registration'],d['result'],'evaluate',inventory=True)
    counts = {}
    for f,meta in data.MARKED.items():
        held = archive['coverage'][meta['group']]['evaluation'][f]
        counts[f] = {}
        for grid in GRIDS:
            pool = pools[f,grid]
            inventory = omissions(f,grid,held)
            _omissions(pool,inventory,held[grid],proof['fields'][f][grid],archive['training_barrier'])
            row = r['evaluations'][f][grid]
            counts[f][grid] = _counts(pool,coverage(f,grid,row),row)
    return _assemble(public,counts)
