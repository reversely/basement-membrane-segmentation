"""Bounded numeric persistence for the scaler and logistic head; never pickle."""

from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from .methods import Fitted, METHODS, features_dim


def save_fitted(path: Path, fitted: Fitted):
    if fitted.method not in METHODS:
        raise ValueError('Unknown method')
    np.savez_compressed(path, method=np.array(fitted.method),
                        mean=fitted.scaler.mean_, scale=fitted.scaler.scale_,
                        coefficients=fitted.head.coef_, intercept=fitted.head.intercept_,
                        iterations=fitted.head.n_iter_)


def load_fitted(path: Path, profile: str):
    with np.load(path, allow_pickle=False) as archive:
        if set(archive.files) != {'method', 'mean', 'scale', 'coefficients', 'intercept', 'iterations'}:
            raise ValueError('Invalid fitted state members')
        method_array = archive['method']
        if method_array.shape != () or method_array.dtype.kind != 'U':
            raise ValueError('Invalid method identifier')
        method = str(method_array.item())
        if method not in METHODS:
            raise ValueError('Unknown method')
        dimension = features_dim(method, profile)
        arrays = {key: archive[key] for key in ('mean', 'scale', 'coefficients', 'intercept', 'iterations')}
    shapes = {'mean': (dimension,), 'scale': (dimension,), 'coefficients': (1, dimension),
              'intercept': (1,), 'iterations': (1,)}
    for key, value in arrays.items():
        if value.shape != shapes[key] or value.dtype.kind not in 'fiu' or not np.isfinite(value).all():
            raise ValueError(f'Invalid fitted state array: {key}')
    if np.any(arrays['scale'] <= 0):
        raise ValueError('Scaler scale must be positive')
    scaler = StandardScaler()
    scaler.mean_, scaler.scale_ = arrays['mean'], arrays['scale']
    scaler.n_features_in_ = dimension
    head = LogisticRegression()
    head.coef_, head.intercept_ = arrays['coefficients'], arrays['intercept']
    head.classes_ = np.array([0, 1])
    head.n_features_in_ = dimension
    head.n_iter_ = arrays['iterations']
    return Fitted(method, scaler, head)
