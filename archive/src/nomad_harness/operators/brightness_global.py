"""B control. The added channel uses one pair of moments for the image."""
import numpy as np
from support import moments


def features(image,pitch):
    channels = moments(image,pitch,(50,100,250,500))
    pixels = channels[0]
    residue = (pixels-pixels.mean())/max(pixels.std(),1/255)
    return np.stack([*channels,residue],axis=-1)
