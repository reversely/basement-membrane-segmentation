"""B. Add the intensity residual standardized at 500 nm."""
import numpy as np
from support import moments


def features(image,pitch):
    channels = moments(image,pitch,(50,100,250,500))
    mean,std = channels[-2:]
    residue = (channels[0]-mean)/np.maximum(std,1/255)
    return np.stack([*channels,residue],axis=-1)
