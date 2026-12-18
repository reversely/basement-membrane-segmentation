"""D. Omit the most distant support before testing a directional replacement."""
import numpy as np
from support import moments


def features(image,pitch):
    return np.stack(moments(image,pitch,(50,100,250)),axis=-1)
