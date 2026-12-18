"""The numeric procedure for a single training recipe and a frozen map.

There are no search IDs, test filenames, evaluation targets or paths in a
procedure. Selection and authorization belong to the controller.
"""
from dataclasses import asdict, dataclass

import numpy as np

from . import encoder, grid_features, methods, smoothing


BASES = ('L', 'W', 'E', 'W+E')
BRIGHTNESS = ('B-local', 'B-global')
DIRECTION = ('along', 'transverse')
WIDE = (*BRIGHTNESS, *DIRECTION, 'W-no500')


@dataclass(frozen=True)
class Procedure:
    method: str
    pitch: str = 'native'
    grid: str = 'native'
    smooth_nm: int = 0

    def __post_init__(self):
        if type(self.method) is not str or self.method not in (*BASES, 'N', *WIDE, *(v+'+E' for v in WIDE)):
            raise ValueError('Unsupported training recipe')
        if self.pitch not in ('native', 'fixed') or (self.pitch != 'native' and self.method not in BASES):
            raise ValueError('Physical sampling requires a benchmark branch')
        if self.grid not in ('native', 'half', 'whole', 'average', 'overlap'):
            raise ValueError('Unknown token grid')
        if self.grid != 'native' and not self.encoded:
            raise ValueError('An encoder grid needs an encoder')
        if type(self.smooth_nm) is not int or self.smooth_nm not in (0, *smoothing.SCALES):
            raise ValueError('Unknown smoothing scale')
        if self.smooth_nm and (self.method not in ('W', 'W+E') or self.pitch != 'native' or self.grid != 'native'):
            raise ValueError('The smoothing pair requires its unchanged W or W+E parent')
        if self.changes > 2:
            raise ValueError('More than two changes from a benchmark')

    @property
    def encoded(self):
        return self.method == 'E' or self.method.endswith('+E')

    @property
    def branch(self):
        return self.method.removesuffix('+E') if self.method != 'E' else None

    @property
    def changes(self):
        return sum((self.method not in BASES, self.pitch != 'native', self.grid != 'native', bool(self.smooth_nm)))

    @property
    def head(self):
        """Identity of training. Map-only interventions must reuse this exact fit."""
        return Procedure(self.method, self.pitch)

    @property
    def width(self):
        if self.method == 'N':
            return methods.features_dim('W+E', 'study')
        native = methods.features_dim(self.branch, 'study') if self.branch else 0
        return native + (encoder.CHANNELS if self.encoded else 0)

    @property
    def grids(self):
        if not self.encoded:
            return ()
        half, whole = grid_features.OFFSETS
        core = encoder.CORE
        native = (0, core)
        return {'native': (native,), 'half': ((half, core),), 'whole': ((whole, core),),
                'average': (native, (half, core)), 'overlap': ((0, core//2),)}[self.grid]

    def record(self):
        return asdict(self)

    def schema(self):
        """Numeric-only persistence. Dimensions come from the authorized recipe."""
        d = self.width
        state = dict(mean=((d,), np.float64), scale=((d,), np.float64),
                     coefficients=((1, d), np.float64), intercept=((1,), np.float64),
                     iterations=((1,), np.int32))
        if self.method == 'N':
            native = methods.features_dim('W', 'study')
            state.update(native_mean=((native,), np.float64), native_scale=((native,), np.float64),
                         matrix=((native, encoder.CHANNELS), np.float32))
        return state
