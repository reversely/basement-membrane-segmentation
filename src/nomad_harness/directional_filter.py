"""Image-only directional propagation of one frozen score field."""
from dataclasses import dataclass
from functools import cached_property, lru_cache
import math
from numbers import Real

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve

from .proposals import tensor_components


ARMS = ('aligned', 'perpendicular', 'shuffled', 'isotropic', 'contrast')
# The two physical supports shared by Phase 4 L and the registered smoothing
# comparison. Keep the label-aware smoothing evaluator outside this module.
SCALES_NM = (50, 100)
_DIRECTIONS = ARMS[:3]
# Phase 4 C, including the strict principal-variance test. The angular
# average removes the reference normal from the contrast control.
_RATIO = 4
_IMAGE_SIGMA_NM = 10
_CONTRAST_RADIUS_NM = 100
_GREY_FLOOR = 1  # Phase 5 B, in the original 8-bit acquisition units.


def _readonly(value):
    value.setflags(write=False)
    return value


@lru_cache(maxsize=len(SCALES_NM))
def _circle(radius):
    """Exact angular integral of the bilinear interpolant on a circle in pixels.

    Cell boundaries partition the first quadrant into arcs. Integrate 1, x, y
    and xy on each arc to obtain the four bilinear coefficients. Reflections
    cover the full circle without choosing any preferred sampling angles.
    """
    extent = math.ceil(radius)
    angles = np.arcsin(np.arange(extent) / radius)
    breaks = np.unique(np.r_[angles, np.pi/2-angles])
    width = np.diff(breaks)
    mid = breaks[:-1] + width/2
    x, y = radius*np.cos(mid), radius*np.sin(mid)
    i, j = np.floor(x).astype(np.intp), np.floor(y).astype(np.intp)
    first = np.sinc(width/(2*np.pi))
    ex, ey = x*first, y*first
    exy = x*y*np.sinc(width/np.pi)
    dx, dy = ex-i, ey-j
    both = exy - j*ex - i*ey + i*j
    kernel = np.zeros((2*extent+1, 2*extent+1), dtype=np.float64)
    for u, v, w in ((i, j, 1-dx-dy+both), (i+1, j, dx-both),
                    (i, j+1, dy-both), (i+1, j+1, both)):
        # Linear interpolation is nonnegative. Cancellation on very short
        # arcs can put an endpoint's coefficient just outside its domain.
        mass = width*np.clip(w, 0, 1)
        for sy in (-1, 1):
            for sx in (-1, 1):
                np.add.at(kernel, (extent+sy*v, extent+sx*u), mass)
    kernel = kernel + kernel.T
    return _readonly(kernel / kernel.sum())


@dataclass(frozen=True)
class Geometry:
    image: np.ndarray
    pitch: float
    seed: int
    confidence: np.ndarray
    orientation: np.ndarray

    @cached_property
    def max_confidence(self):
        return float(self.confidence.max())

    @cached_property
    def shuffled(self):
        """Permute unoriented axes only. Each pixel keeps its own confidence."""
        active = self.confidence > 0
        magnitude = self.confidence[active]
        axes = self.orientation[active] / magnitude
        rng = np.random.Generator(np.random.PCG64(self.seed))
        field = np.zeros_like(self.orientation)
        field[active] = magnitude * rng.permutation(axes)
        return _readonly(field)

    @cached_property
    def contrast(self):
        """Unsigned angular mean of the signed side-minus-centre contrast."""
        smooth = ndi.gaussian_filter(self.image.astype(np.float64), _IMAGE_SIGMA_NM/self.pitch, mode='reflect')
        ring = _circle(_CONTRAST_RADIUS_NM/self.pitch)
        side = fftconvolve(np.pad(smooth, len(ring)//2, mode='symmetric'), ring, mode='valid')
        return _readonly(np.maximum(np.abs(side-smooth), _GREY_FLOOR))


def prepare(image, pitch, *, seed):
    """Build reusable guidance from a clean plane, its physical pitch and a fixed field seed."""
    if (image.ndim != 2 or image.dtype != np.uint8 or not image.size
            or not math.isfinite(pitch) or pitch <= 0 or pitch*math.sqrt(2) >= min(SCALES_NM)
            or not isinstance(seed, (int, np.integer)) or isinstance(seed, bool) or seed < 0):
        raise ValueError('Expected a clean uint8 plane, resolved physical supports and a nonnegative field seed')
    rr, rc, cc = tensor_components(image, pitch)
    trace = rr + cc
    delta = np.hypot(cc-rr, 2*rc)
    # (trace + delta) / (trace - delta) > ratio, without dividing by lambda_min.
    reliable = (_RATIO+1)*delta > (_RATIO-1)*trace
    confidence = np.zeros_like(trace)
    confidence[reliable] = np.minimum(delta[reliable]/trace[reliable], 1)
    # c exp(2i theta) represents the smaller eigenvector without an arbitrary sign.
    orientation = np.zeros(image.shape, dtype=np.complex128)
    orientation[reliable] = ((cc[reliable]-rr[reliable]) - 2j*rc[reliable]) / delta[reliable]
    orientation *= confidence
    return Geometry(_readonly(image.copy()), float(pitch), int(seed), _readonly(confidence), _readonly(orientation))


def _sample(field, rows, columns):
    dtype = np.complex128 if np.iscomplexobj(field) else np.float64
    return ndi.map_coordinates(field, (rows, columns), output=dtype, order=1, mode='reflect', prefilter=False)


def _rays(geometry, rows, columns, radius, arm):
    """Return the two antipodal donors and their relative angular agreement."""
    field = geometry.shuffled if arm == 'shuffled' else geometry.orientation
    centre = field[rows, columns] / geometry.confidence[rows, columns]
    theta = np.angle(centre)/2
    dr, dc = radius*np.cos(theta), radius*np.sin(theta)
    if arm == 'perpendicular':
        dr, dc = -dc, dr
    # Rotating both axes by 90 degrees preserves their mutual agreement.
    # The axial dot product is cos(2 delta). A directionless donor has
    # the angular mean of cos²(delta), with no preferred direction.
    def vote(sign):
        local = _sample(field, rows+sign*dr, columns+sign*dc)
        # Interpolation is convex and the centre has unit modulus.
        bound = geometry.max_confidence
        return 1 + np.clip((local*centre.conjugate()).real, -bound, bound)
    plus, minus = vote(1), vote(-1)
    mass = plus+minus
    return dr, dc, np.divide(plus, mass, out=np.zeros_like(plus), where=mass > 0), mass > 0


@dataclass(frozen=True)
class Propagation:
    score: np.ndarray
    neighbors: dict
    confidence: np.ndarray

    def mix(self, arm, strength):
        """One convex step. The caller supplies one training-locked strength for every arm."""
        if (arm not in self.neighbors or not isinstance(strength, Real) or isinstance(strength, bool)
                or not math.isfinite(strength) or not 0 <= strength <= 1):
            raise ValueError('Expected an evaluated arm and a finite strength in [0, 1]')
        out = self.score.copy()
        active = self.confidence > 0
        weight = self.confidence[active]*strength
        out[active] = (1-weight)*self.score[active] + weight*self.neighbors[arm][active]
        return out


def propagate(geometry, score, radius_nm, *, arms=ARMS):
    """Evaluate matched unit-mass neighbor votes. No threshold, target or field label is read."""
    arms = tuple(arms)
    if (not arms or len(set(arms)) != len(arms) or not set(arms) <= set(ARMS)
            or radius_nm not in SCALES_NM or score.shape != geometry.image.shape
            or score.dtype != np.float32 or not np.isfinite(score).all()):
        raise ValueError('Expected registered arms, physical radius and matching finite float32 scores')
    radius = radius_nm/geometry.pitch
    border = math.ceil(radius)
    confidence = geometry.confidence.copy()
    confidence[:border] = confidence[-border:] = 0
    confidence[:, :border] = confidence[:, -border:] = 0
    rows, columns = np.nonzero(confidence)
    votes = {m: score.copy() for m in arms}
    if len(rows):
        # For full-rank donors the isotropic uncertainty term is strictly
        # positive. At rank one, check every directional arm for zero joint
        # support even during an aligned-only calibration call.
        check_all = geometry.max_confidence == 1
        supported = np.ones(len(rows), dtype=bool)
        for arm in _DIRECTIONS:
            if arm not in arms and not check_all:
                continue
            dr, dc, weight, available = _rays(geometry, rows, columns, radius, arm)
            supported &= available
            if arm in arms:
                a = _sample(score, rows+dr, columns+dc)
                b = _sample(score, rows-dr, columns-dc)
                votes[arm][rows, columns] = weight*a + (1-weight)*b
        confidence[rows[~supported], columns[~supported]] = 0
        if not np.all(supported):
            for values in votes.values():
                values[rows[~supported], columns[~supported]] = score[rows[~supported], columns[~supported]]
            rows, columns = rows[supported], columns[supported]
        if 'isotropic' in arms or 'contrast' in arms:
            ring = _circle(radius)
            def average(field):
                return fftconvolve(field, ring, mode='same')[rows, columns]
            if 'isotropic' in arms:
                votes['isotropic'][rows, columns] = average(score.astype(np.float64))
            if 'contrast' in arms:
                contrast = geometry.contrast
                votes['contrast'][rows, columns] = average(contrast*score) / average(contrast)
    return Propagation(_readonly(score.copy()), {m: _readonly(v) for m, v in votes.items()}, _readonly(confidence))
