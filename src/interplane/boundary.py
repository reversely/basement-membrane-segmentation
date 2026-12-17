"""Flank-only prediction of native TEM profiles, then independent image assessment.

Pin this module, RELEASE and MANIFEST. The original gradient observations
are part of the published lock. No current microscopy implementation is
imported or substituted for those observations. The supervisor seals all
field predictions before authorizing evaluate(), the sole full-image reader.
"""
from collections import Counter
from contextlib import closing, contextmanager
import hashlib
import json
from math import ceil, fsum
from pathlib import Path
import sqlite3

import numpy as np


PROJECT = Path(__file__).resolve().parents[2]
RELEASE = PROJECT/'docs'/'progress'/'microscopy-interplane.json'
MANIFEST = PROJECT/'docs'/'reference'/'nomad_inputs.json'
BANDS = ('gradient', 'flat', 'sloping')
ARMS = (*BANDS, 'no_band')
CANDIDATE = 'sloping'
CONTROLS = tuple(a for a in ARMS if a != CANDIDATE)


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _digest(data):
    # Canonical JSON used by microscopy.store.packed and microscopy.records.digest.
    return _sha(json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())


def _seal(**data):
    return dict(data, receipt=_digest(data))


def _verify(data):
    if data.get('receipt') != _digest({k:v for k,v in data.items() if k != 'receipt'}):
        raise ValueError('Boundary receipt changed')


def _read_lock(root, release):
    """Read only pre-reveal records, verifying them against the public journal."""
    phases = ('plan', 'prediction', 'locked')
    public = [(e['seq'], e['phase'], e['name'], e['hash'])
              for e in release['events'] if e['phase'] in phases]
    uri = (root/'workspace.sqlite').as_uri()+'?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        rows = db.execute("""
            SELECT seq, phase, name, hash, workspace, payload FROM interplane
            WHERE study=? AND phase IN ('plan','prediction','locked') ORDER BY seq
        """, (release['study'],)).fetchall()
        batch = db.execute("SELECT workspace FROM analysis WHERE id=? AND state='completed'",
                           (release['plan']['batch'],)).fetchone()
    if (not batch or not rows or [r[:4] for r in rows] != public
            or rows[0][1] != 'plan' or rows[-1][1] != 'locked'
            or not release['locked_before_reveal'] or not release['held_groups_excluded']):
        raise ValueError('Missing or changed pre-reveal journal')
    records = {}
    for _, phase, name, sha, workspace, payload in rows:
        if workspace != batch[0] or _sha(payload.encode()) != sha:
            raise ValueError('Different workspace or corrupt original receipt')
        records[phase, name] = json.loads(payload)
    plan, locked = records['plan', ''], records['locked', '']
    if (plan != release['plan'] or plan.get('parent') or _digest(locked) != release['lock']
            or locked != {f:r['locked'] for f,r in release['packets'].items()}
            or len(rows) != len(locked)+2 or set(locked) != set(plan['group'])):
        raise ValueError('Original gradient control is not bound to the released lock')
    return batch[0], {f:records['prediction', f] for f in locked}


def _path(root, field):
    path = root/'arrays'/field['array']/'0.npy'
    if path.resolve(strict=True) != path:
        raise ValueError('Redirected native array')
    return path


@contextmanager
def _reader(root, field):
    """Read the NPY header and explicitly seek only to registered flank samples."""
    with _path(root, field).open('rb', buffering=0) as stream:
        fmt = np.lib.format
        version = fmt.read_magic(stream)
        header = {(1, 0):fmt.read_array_header_1_0, (2, 0):fmt.read_array_header_2_0}
        if version not in header:
            raise ValueError('Unrecognized native array format')
        shape, fortran, dtype = header[version](stream)
        start = stream.tell()
        if (list(shape) != field['shape'] or fortran or dtype != np.uint8
                or stream.seek(0, 2) != start+shape[0]*shape[1]):
            raise ValueError('Expected the registered native row-major uint8 field')

        def read(site, flank):
            x, y = site['origin']
            r, row = site['radius'], flank['row']
            if (row == y or not 0 <= row < shape[0] or not r <= x < shape[1]-r
                    or flank not in site['flanks'] or row in field['withheld']):
                raise ValueError('Unauthorized native row')
            stream.seek(start + row*shape[1]+x-r)
            data = stream.read(2*r+1)
            if len(data) != 2*r+1 or ('sha256' in flank and _sha(data) != flank['sha256']):
                raise ValueError('Changed raw flank')
            return np.frombuffer(data, dtype=np.uint8)

        yield read


def _site(field, source, key, grid, extent):
    x, y = source['x'], source['y']
    px, py = field['pitch_nm']
    rows, stations = source['rows'], source['stations']
    expected = (y+np.rint(np.asarray(grid)/py).astype(int)).tolist()
    # As in the recorded selector, a duplicate native row contributes once.
    indices = sorted({expected[i]:i for i,v in enumerate(grid) if 50 <= abs(v) <= extent}.values())
    if (rows != expected or stations != indices or len(source['context']) != len(grid)
            or source['radius'] != ceil(400/px) or y not in field['withheld']
            or any(rows[i] in field['withheld'] for i in stations)
            or any(pair is not None and i not in stations for i,pair in enumerate(source['context']))):
        raise ValueError('Different native stations or target exposure in '+key)
    flanks = []
    for sign in (-1, 1):
        candidates = [i for i in stations if sign*(rows[i]-y) > 0]
        if not candidates:
            raise ValueError('Missing original flank in '+key)
        # Select on position alone, including an original detector abstention.
        i = min(candidates, key=lambda j:abs(rows[j]-y))
        flanks.append(dict(station=i, nominal_nm=grid[i], row=rows[i],
                           offset_nm=(rows[i]-y)*py, gradient=source['context'][i]))
    return dict(id=key, origin=[x,y], radius=source['radius'], flanks=flanks)


def inventory(root: Path) -> dict:
    """Bind the original study, clean inputs and two flank slices per site."""
    root = Path(root).resolve(strict=True)
    document, inputs = RELEASE.read_bytes(), MANIFEST.read_bytes()
    release, manifest = json.loads(document), json.loads(inputs)
    workspace, locked = _read_lock(root, release)
    plan, fields = release['plan'], {}
    if set(locked) != set(manifest['fields']) or len(locked) != release['fields']:
        raise ValueError('Incomplete TEM study')
    height, width = manifest['shape_yx']
    for name, record in sorted(locked.items()):
        spec = manifest['fields'][name]
        source, packet = spec['image'], release['packets'][name]
        sha = source['sha256_uint8_c_order']
        pitch = [source['axis_i_step_nm'], source['axis_j_step_nm']]
        footprint = record['footprint']
        array = f'{sha}-{width}x{height}-1'
        if (record['field'] != name or record['group'] != spec['group'] or record['pitch'] != pitch
                or plan['group'][name] != spec['group'] or plan['input_arrays'][name] != array
                or _digest(record) != packet['locked'] or record['packet'] != packet['packet']
                or footprint['method'] != packet['site_selection']
                or footprint['selected'] != len(record['sites']) or not record['sites']):
            raise ValueError('Changed field identity or selection for '+name)
        held = np.zeros(height, dtype=bool)
        for centre in footprint['centres']:
            held |= abs(np.arange(height)-centre)*pitch[1] <= 30
        if np.flatnonzero(held).tolist() != footprint['withheld']:
            raise ValueError('Invalid target exclusion in '+name)
        field = fields[name] = dict(field=name, group=record['group'], pitch_nm=pitch,
                                    array=array, sha256=sha, shape=[height,width],
                                    packet=packet['packet'], locked=packet['locked'],
                                    withheld=footprint['withheld'], sites={})
        with _reader(root, field) as read:
            for index, original in enumerate(record['sites'], 1):
                key = f'{name}-{index}'
                site = _site(field, original, key, plan['grid']['stations'], plan['extent'])
                for flank in site['flanks']:
                    flank['sha256'] = _sha(read(site, flank))
                field['sites'][key] = site
    count = sum(len(f['sites']) for f in fields.values())
    if count != release['replayed']:
        raise ValueError('Incomplete set of released sites')
    return _seal(study=release['study'], batch=plan['batch'], workspace=workspace,
                 plan=_digest(plan), lock=release['lock'], count=count, fields=fields,
                 release_sha256=_sha(document), manifest_sha256=_sha(inputs),
                 gradient=dict(source='prediction.sites.context', centre=0, prior=None,
                               operator_sha256=plan['code']['interplane_inputs']))


def _admissible(left, right):
    return -200 <= left < right <= 200 and 15 <= right-left <= 200 and abs(left+right) <= 120


def _abstain(reason):
    return dict(available=False, reason=reason)


def _model(a, b, d, edges):
    return dict(available=True, a=a, b=b, d=d, edges_nm=edges,
                width_nm=None if edges is None else edges[1]-edges[0])


def _fit(line, x, pitch, gradient):
    """Enumerate all native intervals. Rank by exact least-squares reduction.

    t is the integer column relative to the centre and sums to zero. For a
    band indicator z, remove its projection on (1,t) or just (1). The
    reduction is <residual z,I>² / ||residual z||², provided the signed
    depth is positive. Integer cross products give exact ties in each search.
    """
    n, radius = len(line), len(line)//2
    values = line.tolist()
    total = sum(values)
    moment = sum((i-radius)*v for i,v in enumerate(values))
    squares = n*(n*n-1)//12
    prefix = [0]
    for v in values:
        prefix.append(prefix[-1]+v)
    mids = (x[:-1]+pitch/2).tolist()

    def terms(i, j, tilted):
        # Pixels i through j-1 are inside. Each side retains exterior data.
        size = j-i
        span = size*(i+j-1-2*radius)//2 if tilted else 0
        scale = squares if tilted else 1
        dark = (size*total - n*(prefix[j]-prefix[i]))*scale + n*span*moment
        norm = size*(n-size)*scale - n*span*span
        return dark, norm

    def readout(pair):
        if pair is None:
            return _abstain('Original gradient abstained')
        left, right = pair
        if not _admissible(left, right):
            return _abstain('Outside shared edge bounds')
        i, j = map(int, np.searchsorted(x, pair))
        if (not 0 < i < j < n or left != mids[i-1] or right != mids[j-1]):
            raise ValueError('Endpoints must fall on original native pixel midpoints')
        dark, norm = terms(i, j, True)
        if norm <= 0 or dark <= 0:
            return _abstain('No positive full-rank affine depth')
        depth = dark/norm
        span = (j-i)*(i+j-1-2*radius)//2
        model = _model((total+depth*(j-i))/n, (moment+depth*span)/(squares*pitch),
                       depth, [left,right])
        model['half_pixels'] = [2*(k-radius)-1 for k in (i,j)]
        return model

    eligible = [(i, v) for i,v in enumerate(mids, 1) if abs(v) <= 200]
    best = {}
    for pos, (i, left) in enumerate(eligible):
        for j, right in eligible[pos+1:]:
            if not _admissible(left, right):
                continue
            for arm in ('flat', 'sloping'):
                dark, norm = terms(i, j, arm == 'sloping')
                if norm <= 0 or dark <= 0:
                    continue
                gain = dark*dark
                old = best.get(arm)
                if old is None or gain*old[1] > old[0]*norm:
                    best[arm] = (gain, norm, [left,right])
                elif gain*old[1] == old[0]*norm:
                    best[arm] = (gain, norm, None)
    fitted = dict(no_band=_model(total/n, moment/(squares*pitch), 0.0, None),
                  gradient=readout(gradient))
    for arm in ('flat', 'sloping'):
        if arm not in best:
            fitted[arm] = _abstain('No positive full-rank band')
        elif best[arm][2] is None:
            fitted[arm] = _abstain('Tied minimum')
        else:
            # Refit exactly the same affine readout for all fixed endpoints.
            pair = best[arm][2]
            fitted[arm] = dict(readout(pair), selected_nm=pair)
    return fitted


def _interpolate(before, after, offset, span, pitch):
    lost = [side+' flank: '+m['reason'] for side,m in (('Upper',before), ('Lower',after))
            if not m['available']]
    if lost:
        return _abstain(' / '.join(lost))

    def blend(u, v):
        return (u*(span-offset)+v*offset)/span

    edges = None
    brackets = None
    if before['edges_nm'] is not None:
        # Interpolated midpoints can coincide exactly with pixel centres.
        # Compute ceil(x/pitch) on the integer lattice before converting to nm.
        numerator = [u*(span-offset)+v*offset for u,v in
                     zip(before['half_pixels'], after['half_pixels'], strict=True)]
        brackets = [-(-k//(2*span)) for k in numerator]
        edges = [k/(2*span)*pitch for k in numerator]
    model = _model(*(blend(before[k], after[k]) for k in ('a','b','d')), edges)
    model['first_at_or_after_px'] = brackets
    return model


def _x(site, pitch):
    return np.arange(-site['radius'], site['radius']+1)*pitch


def predict(root: Path, inventory: dict, field: str) -> dict:
    """Fit the two permitted rows independently. No central line or drawing is read."""
    _verify(inventory)
    spec = inventory['fields'][field]
    pitch = spec['pitch_nm'][0]
    sites = {}
    with _reader(Path(root).resolve(strict=True), spec) as read:
        for key, site in spec['sites'].items():
            x = _x(site, pitch)
            flanks = []
            for flank in site['flanks']:
                line = read(site, flank)
                left = float(np.median(line[(-400 <= x) & (x <= -200)]))
                right = float(np.median(line[(200 <= x) & (x <= 400)]))
                flanks.append(dict(row=flank['row'], sha256=flank['sha256'],
                                   exterior=[left,right], asymmetry=abs(right-left),
                                   arms=_fit(line, x, pitch, flank['gradient'])))
            upper, lower = flanks
            offset, span = site['origin'][1]-upper['row'], lower['row']-upper['row']
            arms = {arm:_interpolate(upper['arms'][arm], lower['arms'][arm], offset, span, pitch)
                    for arm in ARMS}
            sites[key] = dict(id=key, flanks=flanks, lower_weight=offset/span, arms=arms,
                              asymmetry=(upper['asymmetry']+lower['asymmetry'])/2)
    return _seal(field=field, group=spec['group'], inventory=inventory['receipt'], sites=sites)


def _bound(inventory, field, record):
    _verify(record)
    spec = inventory['fields'][field]
    if (record['inventory'] != inventory['receipt'] or record['field'] != field
            or record['group'] != spec['group'] or record['sites'].keys() != spec['sites'].keys()
            or any(s['id'] != key or set(s['arms']) != set(ARMS) for key,s in record['sites'].items())):
        raise ValueError('Incomplete or mismatched boundary record')
    return spec


def _measure(line, x, model, start):
    if not model['available']:
        return _abstain(model['reason'])
    estimate = model['a'] + model['b']*x
    pair = model['edges_nm']
    evidence = dict(left=None, right=None, joint=None, transitions=None)
    if pair is not None:
        # The first sample at or beyond the endpoint is compared to its
        # immediate predecessor. There is no peak search in the held row.
        i, j = [len(line)//2+k for k in model['first_at_or_after_px']]
        if not 0 < i < j < len(line):
            raise ValueError('Interpolated edges lack native support')
        estimate[i:j] -= model['d']
        transitions = []
        for k in (i,j):
            a, b = map(int, line[k-1:k+1])
            transitions.append(dict(columns=[start+k-1,start+k], levels=[a,b], delta=b-a))
        left, right = transitions[0]['delta'] < 0, transitions[1]['delta'] > 0
        evidence = dict(left=left, right=right, joint=left and right, transitions=transitions)
    use = abs(x) <= 200
    error = float(np.mean(abs(estimate[use]-line[use])))
    return dict(available=True, mae=error, width_nm=model['width_nm'], edges_nm=pair, **evidence)


def evaluate(root: Path, inventory: dict, field: str, predictions: dict) -> dict:
    """Post-seal only. Authenticate the whole source before exposing the centre."""
    _verify(inventory)
    spec = _bound(inventory, field, predictions)
    raw = np.load(_path(Path(root).resolve(strict=True), spec), allow_pickle=False)
    if (list(raw.shape) != spec['shape'] or raw.dtype != np.uint8
            or not raw.flags.c_contiguous or _sha(raw) != spec['sha256']):
        raise ValueError('Original native image does not match the published acquisition')
    sites = {}
    for key, site in spec['sites'].items():
        x0, y0 = site['origin']
        start, stop = x0-site['radius'], x0+site['radius']+1
        predicted = predictions['sites'][key]
        for flank, observed in zip(site['flanks'], predicted['flanks'], strict=True):
            if (flank['row'] != observed['row'] or flank['sha256'] != observed['sha256']
                    or _sha(raw[flank['row'],start:stop]) != flank['sha256']):
                raise ValueError('Flank differs from the verified acquisition')
        line = raw[y0,start:stop]
        x = _x(site, spec['pitch_nm'][0])
        arms = {a:_measure(line,x,predicted['arms'][a],start) for a in ARMS}
        sites[key] = dict(id=key, row=y0, sha256=_sha(line), pixels=int((abs(x) <= 200).sum()),
                          arms=arms, common=all(v['available'] for v in arms.values()))
    return _seal(field=field, group=spec['group'], inventory=inventory['receipt'],
                 prediction=predictions['receipt'], source=spec['sha256'], sites=sites)


def _mean(values):
    # Never drop an unavailable field or change the number of regions.
    return fsum(values)/len(values) if values and None not in values else None


def _average(rows):
    return {arm:{k:_mean([row[arm][k] for row in rows])
                 for k in ('mae','left','right','joint','width_nm')} for arm in ARMS}


def _coverage(rows, arm):
    records = [s['arms'][arm] for s in rows]
    available = [r for r in records if r['available']]
    reasons = Counter(r['reason'] for r in records if not r['available'])
    supported = sum(r['joint'] for r in available) if arm in BANDS else None
    return dict(total=len(rows), available=len(available), abstained=sum(reasons.values()),
                supported=supported, supported_fraction=None if supported is None else supported/len(rows),
                reasons=dict(sorted(reasons.items())))


def _delta(a, b):
    return None if a is None or b is None else a-b


def _aggregate(rows, children=None):
    common = [r['arms'] for r in rows if r['common']]
    metrics = _average(common if children is None else [row['metrics'] for row in children])
    coverage = {a:_coverage(rows,a) for a in ARMS}
    comparisons = {}
    for a in CONTROLS:
        delta = {k:_delta(metrics[CANDIDATE][k], v) for k,v in metrics[a].items()}
        relative = {k:d/metrics[a][k] if d is not None and metrics[a][k] else None
                    for k,d in delta.items()}
        comparisons[a] = dict(delta=delta, relative=relative,
                              supported_delta=_delta(coverage[CANDIDATE]['supported'], coverage[a]['supported']))
    return dict(total=len(rows), common=len(common), metrics=metrics, coverage=coverage,
                comparisons=comparisons)


def summarize(inventory: dict, predictions_by_field: dict, outcomes_by_field: dict) -> dict:
    """Apply the common-site comparison and the separate all-site support guard."""
    _verify(inventory)
    expected = inventory['fields'].keys()
    if predictions_by_field.keys() != expected or outcomes_by_field.keys() != expected:
        raise ValueError('All registered fields must be present in both stages')
    fields, groups, ordered, by_group, evidence = {}, {}, [], {}, {}
    for field in sorted(expected):
        predictions = predictions_by_field[field]
        outcomes = outcomes_by_field[field]
        spec = _bound(inventory, field, predictions)
        _bound(inventory, field, outcomes)
        if outcomes['prediction'] != predictions['receipt'] or outcomes['source'] != spec['sha256']:
            raise ValueError('Evaluation was not made on these predictions and native pixels')
        group = spec['group']
        evidence[field] = dict(prediction=predictions['receipt'], outcome=outcomes['receipt'])
        rows = list(outcomes['sites'].values())
        for site in rows:
            source = predictions['sites'][site['id']]
            arms = site['arms']
            if (any(arms[a]['available'] != source['arms'][a]['available'] for a in ARMS)
                    or not arms['no_band']['available']
                    or site['common'] != all(arms[a]['available'] for a in ARMS)):
                raise ValueError('Inconsistent availability at '+site['id'])
            ordered.append(dict(id=site['id'], group=group, field=field,
                                asymmetry=source['asymmetry'], common=site['common'],
                                mae_delta=_delta(arms[CANDIDATE].get('mae'),arms['flat'].get('mae'))))
        fields[field] = dict(group=group, **_aggregate(rows))
        by_group.setdefault(group, []).extend(rows)
    for group, rows in sorted(by_group.items()):
        members = [f for f,row in fields.items() if row['group'] == group]
        groups[group] = dict(fields=members, **_aggregate(rows, [fields[f] for f in members]))
    overall = _aggregate([r for rows in by_group.values() for r in rows], groups.values())
    if overall['total'] != inventory['count']:
        raise ValueError('Incomplete site evidence')
    unresolved = [f for f,stats in fields.items() if not stats['common']]
    failures = []
    for control, values in overall['comparisons'].items():
        delta = values['delta']
        if delta['mae'] is not None and delta['mae'] >= 0:
            failures.append('Common-site error did not fall versus '+control)
        if control in BANDS:
            if delta['joint'] is not None and delta['joint'] <= 0:
                failures.append('Paired transition support did not rise versus '+control)
            if values['supported_delta'] < 0:
                failures.append('Fewer supported pairs on all sites versus '+control)
    return dict(candidate=CANDIDATE, controls=list(CONTROLS), inventory=inventory['receipt'],
                prediction_met=None if unresolved else not failures,
                failures=failures, unresolved=unresolved,
                unresolved_reason='No common sites in '+', '.join(unresolved) if unresolved else None,
                evidence=evidence, fields=fields, groups=groups,
                asymmetry=sorted(ordered, key=lambda s:(s['asymmetry'],s['id'])), **overall)
