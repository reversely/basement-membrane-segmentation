"""W. Native intensity and calibrated square moments."""
import numpy as np
from support import moments


def features(image,pitch):
    return np.stack(moments(image,pitch,(50,100,250,500)),axis=-1)
