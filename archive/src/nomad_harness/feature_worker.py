"""Entrypoint inside a single-use numeric container, with a role-specific input volume."""
from pathlib import Path
import sys

import numpy as np


def extract(module,image,pitch,dimension):
    values = module.features(image,pitch)
    if (not isinstance(values,np.ndarray) or values.shape!=(*image.shape,dimension)
            or values.dtype!=np.float32 or not np.isfinite(values).all()):
        raise ValueError('Invalid native feature tensor')
    return values.reshape(-1,dimension)


def score(module,model,image,pitch):
    values = extract(module,image,pitch,len(model.scaler.mean_))
    scores = np.empty(len(values),dtype=np.float32)
    # Match the locked native benchmark's linear-head batching and final dtype.
    for i in range(0,len(values),262144):
        batch = values[i:i+262144]
        scores[i:i+len(batch)] = model.head.decision_function(model.scaler.transform(batch))
    if not np.isfinite(scores).all():
        raise ValueError('Invalid native prediction')
    return scores.reshape(image.shape)


def train(module,data,operator):
    from policy.methods import features_dim, fit
    from policy.metrics import calibrate
    from policy.model_state import save_fitted, load_fitted
    parts = []
    masks,groups = {},{}
    planes = sorted(data.glob('plane-*.npz'))
    for plane in planes:
        with np.load(plane,allow_pickle=False) as fields:
            pixels = fields['image']
            indices = fields['coordinates']
            labels = fields['mask']
            features = extract(module,pixels,fields['pitch'].item(),features_dim(operator,'study'))
            parts.append((features[indices],labels.ravel()[indices].astype(int)))
            masks[plane.stem] = labels
            groups[plane.stem] = fields['group'].item()
            del features
    fitted = fit(parts,operator)
    if int(fitted.head.n_iter_[0])>=fitted.head.max_iter:
        raise RuntimeError('Classifier failed to converge')
    save_fitted(Path('state.npz'),fitted)
    restored = load_fitted(Path('state.npz'),'study')
    scores = {}
    for plane in planes:
        with np.load(plane,allow_pickle=False) as fields:
            prediction = score(module,restored,fields['image'],fields['pitch'].item())
        scores[plane.stem] = prediction
        np.save(plane.stem+'.npy',prediction,allow_pickle=False)
    threshold = calibrate(scores,masks,groups)
    np.save('threshold.npy',np.asarray(threshold,dtype=np.float64),allow_pickle=False)


def infer(module,data):
    from policy.model_state import load_fitted
    model = load_fitted(data/'state.npz','study')
    threshold = np.load(data/'threshold.npy',allow_pickle=False).item()
    with np.load(data/'input.npz',allow_pickle=False) as fields:
        if set(fields.files)!={'image','pitch'}:
            raise ValueError('Invalid inference volume')
        result = score(module,model,fields['image'],fields['pitch'].item())
    np.save('score.npy',result,allow_pickle=False)
    np.save('mask.npy',result>=threshold,allow_pickle=False)


def main():
    path = Path(__file__).resolve().parent
    sys.path.insert(0,str(path))
    import candidate
    role,data = sys.argv[1],Path(sys.argv[2])
    if role=='fit':
        train(candidate,data,sys.argv[3])
    elif role=='infer':
        infer(candidate,data)
    else:
        raise ValueError('Unknown worker role')


if __name__=='__main__':
    main()
