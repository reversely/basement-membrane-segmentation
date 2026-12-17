"""A matched additional native channel in the frozen W+E representation."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .encoder import CHANNELS, CORE, interpolate_points, sample_features, tile_origins
from .methods import _native, features_dim


BRANCHES = {'B-local+E':'B-local','B-global+E':'B-global'}


@dataclass(frozen=True)
class LinearHead:
    method: str
    mean: np.ndarray
    scale: np.ndarray
    weights: np.ndarray
    intercept: float

    def validate(self):
        branch = BRANCHES[self.method]
        width = features_dim(branch,'study')+CHANNELS
        if any(x.shape!=(width,) or x.dtype.kind!='f' or not np.isfinite(x).all()
               for x in (self.mean,self.scale,self.weights)):
            raise ValueError('Invalid joint model dimensions or values')
        if np.any(self.scale<=0) or not np.isfinite(self.intercept):
            raise ValueError('Invalid scaling or intercept')

    @classmethod
    def from_model(cls, model):
        head = cls(model.method,model.scaler.mean_,model.scaler.scale_,
                   model.head.coef_[0],float(model.head.intercept_[0]))
        head.validate()
        return head

    def save(self, path: Path):
        self.validate()
        np.savez_compressed(path,method=np.array(self.method),mean=self.mean,scale=self.scale,
                            weights=self.weights,intercept=np.array(self.intercept))

    @classmethod
    def load(cls, path: Path):
        with np.load(path,allow_pickle=False) as values:
            if set(values.files)!=set(cls.__annotations__):
                raise ValueError('Invalid joint model payload')
            head = cls(values['method'].item(),values['mean'],values['scale'],values['weights'],
                       values['intercept'].item())
        head.validate()
        return head


def sample(method,tokens,image,pitch,indices):
    native = _native(image,pitch,BRANCHES[method])
    return np.column_stack((native.reshape(-1,native.shape[-1])[indices],
                            sample_features(tokens,image.shape,indices)))


def project(tokens, shape, weights):
    if weights.shape!=(CHANNELS,):
        raise ValueError('Incorrect frozen feature dimension')
    result = np.empty(shape,dtype=np.float32)
    for index,(y,x) in enumerate(tile_origins(shape)):
        h,w = min(CORE,shape[0]-y),min(CORE,shape[1]-x)
        token_scores = np.einsum('c,cyx->yx',weights,tokens[index],optimize=False)
        ys,xs = np.indices((h,w))
        result[y:y+h,x:x+w] = interpolate_points(token_scores[None],ys.ravel(),xs.ravel()).reshape(h,w)
    return result


def predict(head, tokens, image, pitch):
    head.validate()
    native = _native(image,pitch,BRANCHES[head.method])
    coeff = head.weights/head.scale
    result = project(tokens,image.shape,coeff[native.shape[-1]:])
    result += np.einsum('c,yxc->yx',coeff[:native.shape[-1]],native,optimize=False).astype(np.float32)
    result += np.float32(head.intercept - np.dot(coeff,head.mean))
    if not np.isfinite(result).all():
        raise ValueError('Invalid joint prediction')
    return result
