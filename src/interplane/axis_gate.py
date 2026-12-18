"""Native TEM tangent selector for the frozen orientation pair.

The only inputs are audited grayscale pixels, aligned score rasters and a
field identifier. The caller authenticates the aligned maps and their original
float32 mean once per grid. No cutoff, drawing or measured outcome is used.
"""
from dataclasses import dataclass
from hashlib import sha256

import numpy as np
from scipy import ndimage as ndi

from nomad_harness.data import MANIFEST, MARKED


SHAPE = tuple(MANIFEST['shape_yx'])
SHIFTS = 999
COHERENCE = 0.5
DERIVATIVE = 1
INTEGRATION = 3
DISTANCES = (2, 4)
RADIUS = max(4*(DERIVATIVE + INTEGRATION), max(DISTANCES))
ACQUIRED, TRANSPOSE, MEAN = 1, -1, 0


def _native(array, dtype):
    if not isinstance(array, np.ndarray) or array.shape != SHAPE or array.dtype != dtype:
        raise ValueError(f'Expected a native {SHAPE} array of {np.dtype(dtype)}')


def _preference(choice):
    _native(choice, np.int8)
    if choice.min() < TRANSPOSE or choice.max() > ACQUIRED:
        raise ValueError('Expected a three-valued orientation preference')


@dataclass(frozen=True, slots=True)
class Prepared:
    field: str
    dy: np.ndarray
    dx: np.ndarray
    coherence: np.ndarray
    supported: np.ndarray
    coherent: np.ndarray

    def counts(self, choice):
        """Unsupported, weak and coherent partition the field. Ties overlap the latter two."""
        _preference(choice)
        if np.any((choice != MEAN) & ~self.supported):
            raise ValueError('Orientation preference outside tangent support')
        supported = int(self.supported.sum())
        coherent = int(self.coherent.sum())
        unsupported = self.supported.size - supported
        border = self.supported.size - (SHAPE[0]-2*RADIUS)*(SHAPE[1]-2*RADIUS)
        tied = int(((choice == MEAN) & self.supported).sum())
        coherent_tied = int(((choice == MEAN) & self.coherent).sum())
        return dict(unsupported=unsupported, border=border, undirected=unsupported-border,
                    supported=supported, weak=supported-coherent, coherent=coherent,
                    tied=tied, weak_tied=tied-coherent_tied, coherent_tied=coherent_tied,
                    coherent_acquired=int(((choice == ACQUIRED) & self.coherent).sum()),
                    coherent_transpose=int(((choice == TRANSPOSE) & self.coherent).sum()))


def prepare(image):
    """Compute the smaller-eigenvalue direction from the native intensity gradients.

    Both Gaussian stages use half-sample reflection and radius 4 sigma. Exclude
    the sum of their radii on each side so no accepted tensor uses reflected
    pixels. This also covers the furthest bilinear score samples. A zero or
    isotropic tensor supplies no direction. Direction components are zero off
    support. Coherence is the eigenvalue gap divided by the trace.
    """
    _native(image, np.uint8)
    checksum = sha256(np.ascontiguousarray(image)).hexdigest()
    fields = [f for f, meta in MARKED.items() if meta['image']['sha256_uint8_c_order'] == checksum]
    if len(fields) != 1:
        raise ValueError('Expected one audited clean grayscale acquisition')
    native = image.astype(np.float64)
    gy, gx = (ndi.gaussian_filter(native, DERIVATIVE, order=order, mode='reflect',
                                  radius=4*DERIVATIVE) for order in ((1, 0), (0, 1)))
    del native
    yy, yx, xx = (ndi.gaussian_filter(a*b, INTEGRATION, mode='reflect', radius=4*INTEGRATION)
                  for a, b in ((gy, gy), (gy, gx), (gx, gx)))
    del gy, gx
    trace = xx + yy
    xx -= yy
    yx *= 2
    del yy
    coherence = np.hypot(xx, yx)
    supported = (trace > 0) & (coherence > 0)
    supported[:RADIUS] = supported[-RADIUS:] = False
    supported[:, :RADIUS] = supported[:, -RADIUS:] = False
    np.divide(coherence, trace, out=coherence, where=supported)
    coherence[~supported] = 0
    np.minimum(coherence, 1., out=coherence)
    coherent = supported & (coherence >= COHERENCE)
    del trace
    # The gradient normal has angle phi from the column axis. Rotate by 90 degrees.
    phi = np.arctan2(yx, xx)
    phi *= 0.5
    del yx, xx
    dy, dx = np.cos(phi), -np.sin(phi)
    dy[~supported] = dx[~supported] = 0
    for array in (dy, dx, coherence, supported, coherent):
        array.flags.writeable = False
    return Prepared(fields[0], dy, dx, coherence, supported, coherent)


def _average(score, y, x, dy, dx):
    def sample(distance):
        return ndi.map_coordinates(score, (y+distance*dy, x+distance*dx), output=np.float64,
                                   order=1, mode='constant', cval=np.nan, prefilter=False)

    # Opposite samples are paired before addition so reversing the tangent is immaterial.
    near, far = DISTANCES
    result = ((sample(near) + sample(-near)) + (sample(far) + sample(-far))) / 4
    if not np.isfinite(result).all():
        raise ValueError('Tangent samples must stay inside the native score raster')
    return result


def choose(prepared, acquired, transpose):
    """Return int8 preferences (+1 acquired, -1 transpose, 0 tie or unsupported).

    A unit tangent moves at least sqrt(2) pixels along one axis at distance
    two. The centre therefore never enters a bilinear stencil. Weak but
    directed pixels also supply preferences for shifts. Applying the coherence
    mask only at destinations keeps the same eligibility in every comparison.
    """
    for score in (acquired, transpose):
        _native(score, np.float32)
        if not np.isfinite(score).all():
            raise ValueError('Expected finite native orientation scores')
    choice = np.full(SHAPE, MEAN, dtype=np.int8)
    # Bound coordinate and interpolation storage independently of field area.
    rows = 128
    for start in range(0, SHAPE[0], rows):
        y, x = np.nonzero(prepared.supported[start:start+rows])
        y += start
        dy, dx = prepared.dy[y, x], prepared.dx[y, x]
        a = _average(acquired, y, x, dy, dx)
        t = _average(transpose, y, x, dy, dx)
        choice[y, x] = np.where(a > t, ACQUIRED, np.where(a < t, TRANSPOSE, MEAN))
    choice.flags.writeable = False
    return choice


def offsets(field):
    """One reproducible field-specific list shared by all grids and area budgets.

    Read SHA-256 blocks as unsigned big-endian integers. Discard the incomplete
    final modulo interval and duplicates before mapping to nonzero row-major
    translations. Positive dy, dx move a preference down and right, wrapping.
    """
    if field not in MARKED:
        raise ValueError('Expected a registered TEM field')
    prefix = b'interplane/axis-gate/shifts/v1\0' + field.encode('ascii') + b'\0'
    n = SHAPE[0]*SHAPE[1]-1
    limit = (1 << 256) // n * n
    seen = {}
    counter = 0
    while len(seen) < SHIFTS:
        word = sha256(prefix + counter.to_bytes(8, 'big')).digest()
        counter += 1
        value = int.from_bytes(word, 'big')
        if value < limit:
            seen[divmod(1 + value % n, SHAPE[1])] = None
    return tuple(seen)


def _pieces(length, shift):
    if type(shift) is not int or not 0 <= shift < length:
        raise ValueError('Expected canonical nonnegative circular offsets')
    yield slice(shift, length), slice(0, length-shift)
    if shift:
        yield slice(0, shift), slice(length-shift, length)


def apply(acquired, transpose, mean, choice, coherent, offset=(0, 0)):
    """Select native centre scores, using the original mean on ties and weak sites.

    Split the circular translation into at most four pairs of slice views.
    Only preference coordinates move. No shifted preference raster is allocated.
    """
    for score in (acquired, transpose, mean):
        _native(score, np.float32)
    _preference(choice)
    _native(coherent, np.bool_)
    dy, dx = offset
    result = mean.copy()
    for y, sy in _pieces(SHAPE[0], dy):
        for x, sx in _pieces(SHAPE[1], dx):
            source, valid = choice[sy, sx], coherent[y, x]
            np.copyto(result[y, x], acquired[y, x], where=valid & (source == ACQUIRED))
            np.copyto(result[y, x], transpose[y, x], where=valid & (source == TRANSPOSE))
    return result
