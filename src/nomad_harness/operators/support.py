"""Native moments shared by the parent and its authorized feature variants."""
import numpy as np
from scipy import ndimage


def moments(image,pitch,radii):
    if image.ndim!=2 or image.dtype!=np.uint8 or not 0<pitch<np.inf:
        raise ValueError('Expected a calibrated plane of native grey values')
    pixels = image.astype(np.float32)/255.0
    squared = pixels*pixels
    channels = [pixels]
    for radius in radii:
        width = 1+2*round(radius/pitch)
        average = ndimage.uniform_filter(pixels,size=width,mode='reflect')
        variance = ndimage.uniform_filter(squared,size=width,mode='reflect') - average**2
        channels.extend((average,np.sqrt(np.maximum(variance,0))))
    return channels
