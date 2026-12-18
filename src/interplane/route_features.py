"""Native, drawing-free route features and separate Phase 4 training contrasts.

The caller authenticates the original drawing and the training exclusion before
calling training(). Nothing in preparation or permutation depends on a drawing,
the requested addresses, a candidate path or the grid. Angles are axial and
measured from the row axis. A zero-confidence pixel is valid with zero alignment.
"""
from dataclasses import dataclass
from hashlib import sha256
import re

import numpy as np
import scipy
from scipy import ndimage as ndi

from nomad_harness import directional_filter, evidence
from nomad_harness.data import MANIFEST, MARKED


REPS = 100
RADIUS_NM = 100
SMOOTH_NM = 10


def _readonly(a):
    a.setflags(write=False)
    return a


def _seed(registration,field,rep):
    if (not isinstance(registration,str) or not re.fullmatch('[a-f0-9]{64}',registration)
            or field not in MARKED or type(rep) is not int or not 0<=rep<REPS):
        raise ValueError('Expected a registration SHA-256, marked field and registered repetition')
    text = f'{registration}|{field}|{rep}'.encode('utf-8')
    return int.from_bytes(sha256(text).digest()[:16],'big')


def _quartiles(values):
    """At most four bins. Every tie belongs to the bin of its lowest rank."""
    if not len(values):
        return np.empty(0,dtype=np.intp),[]
    cuts = np.quantile(values,[.25,.5,.75],method='inverted_cdf')
    return np.searchsorted(cuts,values,side='left'),cuts.tolist()


def _partition(geometry):
    q = geometry.confidence.ravel()
    contrast = geometry.contrast.ravel()
    active = np.flatnonzero(q>0).astype('<i4')
    c,ct = _quartiles(contrast[active])
    b,qt = _quartiles(q[active])
    codes = 4*c+b
    cells,summary = [],[]
    for k in range(16):
        ids = active[codes==k]
        cells.append(_readonly(ids))
        def span(values):
            if not len(ids):
                return None
            samples = values[ids]
            return [float(samples.min()),float(samples.max())]
        summary.append(dict(contrast_bin=k//4,q_bin=k%4,size=len(ids),
                            contrast=span(contrast),q=span(q)))
    details = dict(active=len(active),fixed_zero=int(q.size-len(active)),
                   singleton_cells=sum(len(v)==1 for v in cells),
                   contrast_quartiles=ct,q_quartiles=qt,cells=summary,
                   numpy=np.__version__,scipy=scipy.__version__)
    return tuple(cells),details


@dataclass(frozen=True)
class Prepared:
    field: str
    image_sha256: str
    pitch: float
    smooth: np.ndarray
    confidence: np.ndarray
    axes: np.ndarray
    angles: np.ndarray
    cells: tuple
    strata: dict


def prepare(image,pitch):
    """Bind one full clean TEM field to its audited isotropic calibration."""
    if (not isinstance(image,np.ndarray) or image.dtype!=np.uint8
            or image.shape!=tuple(MANIFEST['shape_yx'])):
        raise ValueError('Require one untouched native uint8 plane')
    image_id = sha256(np.ascontiguousarray(image)).hexdigest()
    fields = [f for f,m in MARKED.items() if m['image']['sha256_uint8_c_order']==image_id]
    if len(fields)!=1:
        raise ValueError('Image does not identify a unique marked acquisition')
    field, = fields
    source = MARKED[field]['image']
    if pitch!=source['axis_i_step_nm'] or pitch!=source['axis_j_step_nm']:
        raise ValueError('Different native pitch')
    # The legacy unrestricted shuffle is never requested. All control seeds
    # below depend on the registration, field identity and repetition.
    geom = directional_filter.prepare(image,pitch,seed=int(image_id,16))
    smooth = ndi.gaussian_filter(geom.image.astype(np.float64),SMOOTH_NM/pitch,mode='reflect')
    cells,strata = _partition(geom)
    q = geom.confidence.ravel()
    axes = np.divide(geom.orientation.ravel(),q,out=np.zeros(q.size,np.complex128),where=q>0)
    angles = np.angle(axes)
    angles[angles==np.pi] = -np.pi
    return Prepared(field,image_id,float(pitch),_readonly(smooth),_readonly(q),
                    _readonly(axes),_readonly(angles),cells,strata)


@dataclass(frozen=True)
class Samples:
    prepared: Prepared
    valid: np.ndarray
    contrast: np.ndarray
    alignment: np.ndarray
    _addresses: np.ndarray
    _tangent_conjugate: np.ndarray

    def permuted(self,registration,field,rep):
        """Return A for this query and diagnostics for the entire field.

        Hash the full row-major donor map as little-endian signed int32.
        Iterate contrast bin first, q bin second, each in ascending order.
        Diagnostics use positive-q destinations, including singleton cells.
        """
        p = self.prepared
        if field!=p.field:
            raise ValueError('Wrong field for prepared features')
        rng = np.random.Generator(np.random.PCG64(_seed(registration,field,rep)))
        donors = np.arange(p.confidence.size,dtype='<i4')
        moved = changed = active = 0
        angular_sum = 0.
        for destinations in p.cells:
            if not len(destinations):
                continue
            sources = rng.permutation(destinations)
            donors[destinations] = sources
            active += len(destinations)
            moved += int(np.count_nonzero(destinations!=sources))
            # Shortest absolute angular distance on the axial circle.
            delta = np.abs(p.angles[destinations]-p.angles[sources])
            delta = np.minimum(delta,2*np.pi-delta)/2
            angular_sum += float(delta.sum())
            changed += int(np.count_nonzero(delta))
        result = np.full(len(self.valid),np.nan)
        ids = self._addresses
        result[self.valid] = p.confidence[ids]*(p.axes[donors[ids]]*self._tangent_conjugate).real
        meta = dict(rep=rep,hash=sha256(donors).hexdigest(),active=active,moved=moved,changed=changed,
                    moved_fraction=moved/active if active else None,
                    changed_fraction=changed/active if active else None,
                    mean_abs_change_rad=angular_sum/active if active else None)
        return _readonly(result),meta


def sample(prepared,pixels,tangents):
    """Evaluate complete ±100 nm profiles. Invalid rows retain position and NaN."""
    pixels,tangents = np.asarray(pixels),np.asarray(tangents)
    if (pixels.ndim!=2 or pixels.shape[1]!=2 or pixels.dtype.kind not in 'iu'
            or tangents.shape!=pixels.shape or tangents.dtype.kind not in 'iuf'):
        raise ValueError('Expected paired N×2 native integer pixels and real row-column tangents')
    tangents = tangents.astype(np.float64,copy=False)
    shape = np.asarray(prepared.smooth.shape)
    valid = ((pixels>=0)&(pixels<shape)).all(axis=1)&np.isfinite(tangents).all(axis=1)
    length = np.hypot(*tangents.T)
    valid &= (length>0)&np.isfinite(length)
    unit = np.divide(tangents,length[:,None],out=np.zeros_like(tangents),where=valid[:,None])
    normals = np.column_stack((-unit[:,1],unit[:,0]))
    distance = np.abs(normals)*RADIUS_NM/prepared.pitch
    valid &= ((pixels-distance>=0)&(pixels+distance<=shape-1)).all(axis=1)
    sites = pixels[valid].astype(np.intp)
    ids = np.ravel_multi_index(sites.T,shape)
    contrast = np.full(len(pixels),np.nan)
    contrast[valid] = evidence.contrast(prepared.smooth,sites,normals[valid],prepared.pitch,RADIUS_NM)
    # exp(-2i phi) removes the arbitrary sign of the supplied tangent.
    conjugate = (unit[valid,0]-1j*unit[valid,1])**2
    alignment = np.full(len(pixels),np.nan)
    alignment[valid] = prepared.confidence[ids]*(prepared.axes[ids]*conjugate).real
    return Samples(prepared,*map(_readonly,(valid,contrast,alignment,ids,conjugate)))


def training(prepared,image,truth,pitch,registration,field):
    """Return centre-minus-flank [C, A, shuffled A × 100], field weights, diagnostics.

    Input truth must be the authenticated boolean mask from study_field.
    Group and field balancing across the allowed training panel is external.
    """
    if (field!=prepared.field or pitch!=prepared.pitch or image.shape!=prepared.smooth.shape
            or image.dtype!=np.uint8 or sha256(np.ascontiguousarray(image)).hexdigest()!=prepared.image_sha256
            or truth.shape!=image.shape or truth.dtype!=np.bool_
            or np.count_nonzero(truth)!=MARKED[field]['drawing']['painted_pixels']):
        raise ValueError('Expected this acquisition and its authenticated training drawing')
    _seed(registration,field,0)
    ref = evidence.reference(image,truth,pitch)
    centres,normals = ref['centres'].astype(np.intp),ref['normals']
    n = len(centres)
    if not truth[tuple(centres.T)].all():
        raise ValueError('A reference station is outside the drawing')
    tangents = np.column_stack((normals[:,1],-normals[:,0]))
    # Station-major order, negative then positive normal. Round absolute
    # coordinates to nearest integer with ties to even, including at odd centres.
    offsets = np.array([-1.,1.])[None,:,None]*normals[:,None,:]*RADIUS_NM/pitch
    flanks = np.rint(centres[:,None,:]+offsets).astype(np.intp).reshape(-1,2)
    station = np.repeat(np.arange(n),2)
    rows = sample(prepared,np.vstack((centres,flanks)),np.vstack((tangents,tangents[station])))
    inside = ((flanks>=0)&(flanks<image.shape)).all(axis=1)
    painted = np.zeros(len(flanks),dtype=bool)
    painted[inside] = truth[tuple(flanks[inside].T)]
    same = (flanks==centres[station]).all(axis=1)
    same |= np.repeat((flanks[::2]==flanks[1::2]).all(axis=1),2)
    keep = np.ones(len(flanks),dtype=bool)
    excluded = {}
    for reason,bad in (('outside',~inside),('coincident',same),('painted',painted),
                       ('centre_profile',~rows.valid[station]),('flank_profile',~rows.valid[n:])):
        excluded[reason] = int(np.count_nonzero(keep&bad))
        keep &= ~bad
    left,right = station[keep],n+np.flatnonzero(keep)
    sides = np.bincount(left,minlength=n)
    used = int(np.count_nonzero(sides))
    weights = 1./(used*sides[left]) if used else np.empty(0)
    matrix = np.empty((len(left),2+REPS))
    matrix[:,0] = rows.contrast[left]-rows.contrast[right]
    matrix[:,1] = rows.alignment[left]-rows.alignment[right]
    permutations = []
    for rep in range(REPS):
        values,details = rows.permuted(registration,field,rep)
        matrix[:,2+rep] = values[left]-values[right]
        permutations.append(details)
    if not np.isfinite(matrix).all():
        raise ValueError('Incomplete feature row')
    metadata = dict(field=field,registration=registration,pitch_nm=prepared.pitch,
                    image_sha256=prepared.image_sha256,truth_sha256=sha256(np.ascontiguousarray(truth)).hexdigest(),
                    stations=n,used_stations=used,rows=len(left),station_exclusions=ref['exclusions'],
                    one_side=int(np.count_nonzero(sides==1)),two_sides=int(np.count_nonzero(sides==2)),
                    excluded=excluded,strata=prepared.strata,permutations=permutations)
    return matrix,weights,metadata
