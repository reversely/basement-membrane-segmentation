"""Resolve the active project's acquisition and evidence locations."""
import os
from pathlib import Path

from nomad_harness.trial_control import PRIVATE


def locations():
    state = PRIVATE.parent
    return {
        'state': state,
        'data': Path(os.environ.get('INTERPLANE_DATA_ROOT', state/'inputs'/'nomad')).resolve(),
        'weights': state/'weights',
        'features': state/'features',
        'microscopy': Path(os.environ.get('MICROSCOPY_ROOT', state/'microscopy')).resolve(),
    }
