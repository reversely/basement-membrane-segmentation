"""One reproducible fit or one blind prediction from the reviewed upstream CoFi sources."""
import hashlib
import json
import os
from pathlib import Path
import random
import sys
import tempfile
import time

os.environ['NO_ALBUMENTATIONS_UPDATE'] = '1'

import cv2
import numpy as np
from PIL import Image
import torch
from torchvision import transforms

import checkpoints
import upstream


def checksum(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def initialize(spec,seed):
    torch.hub.set_dir(str(checkpoints.CACHE))
    cv2.setNumThreads(1)
    torch.set_num_threads(spec['threads'])
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    for name,record in spec['checkpoints'].items():
        if name=='decoder' and spec['action']=='fit':
            continue
        if checksum(checkpoints.DEST/record['file'])!=record['sha256']:
            raise ValueError('Changed pretrained parameters for '+name)


def fit(spec,inputs,out):
    cfg = spec['training']
    upstream_model = upstream.training()
    model = upstream_model.DeepLabV3Wrapper(in_channels=cfg['input_channels'],out_channels=cfg['output_channels'])
    with tempfile.TemporaryDirectory(prefix='cofi-support-') as tmp:
        images,masks = (Path(tmp)/k for k in ('images','masks'))
        images.mkdir()
        masks.mkdir()
        with np.load(inputs/'support.npz',allow_pickle=False) as archive:
            if set(archive.files)!={f+'-'+k for f in spec['train'] for k in ('image','mask')}:
                raise ValueError('Unexpected training images')
            for f in spec['train']:
                image,mask = archive[f+'-image'],archive[f+'-mask']
                if image.dtype!=np.uint8 or mask.dtype!=bool or image.shape!=mask.shape or not mask.any():
                    raise ValueError('Expected a native image and paired drawing')
                Image.fromarray(image).save(images/(f+'.png'))
                Image.fromarray(mask.astype(np.uint8)*255).save(masks/(f+'.png'))
        dataset = upstream_model.SupportDataset(images,masks,tuple(cfg['size']))
        if [Path(x).stem for x in dataset.img_files]!=sorted(spec['train']) or len(dataset)!=3:
            raise ValueError('Inconsistent support')
        dataset.aug.set_random_seed(spec['seed'])
        loader = torch.utils.data.DataLoader(dataset,batch_size=cfg['batch_size'],shuffle=True,num_workers=0)
        optimizer = torch.optim.Adam(model.parameters(),lr=cfg['learning_rate'])
        criterion = torch.nn.BCEWithLogitsLoss()
        epochs = []
        updates = 0
        for epoch in range(cfg['epochs']):
            model.train()
            upstream_model.freeze_batchnorm(model)
            if any(m.training or any(p.requires_grad for p in m.parameters()) for m in model.modules()
                   if isinstance(m,torch.nn.BatchNorm2d)):
                raise ValueError('Unfrozen batch normalization')
            terms = []
            for image,mask in loader:
                optimizer.zero_grad()
                logits = model(image)
                bce = criterion(logits,mask)
                dice = upstream_model.dice_loss(logits,mask)
                loss = cfg['bce']*bce+cfg['soft_dice']*dice
                if not torch.isfinite(loss):
                    raise ValueError('Nonfinite upstream training objective')
                loss.backward()
                optimizer.step()
                terms.append([bce.item(),dice.item(),loss.item()])
                updates += 1
            epoch_loss = dict(zip(('bce','soft_dice','total'),np.mean(terms,axis=0).tolist(),strict=True))
            epochs.append(epoch_loss)
            print(f"    Coarse model  epoch {epoch+1}/{cfg['epochs']}  loss {epoch_loss['total']:.5f}",flush=True)
    weights = out/'trained.pth'
    torch.save(model.state_dict(),weights)
    return dict(train=spec['train'],updates=updates,epochs=epochs,fitted_state_hash=checksum(weights))


def coarse(image,spec,weights):
    if checksum(weights)!=spec['state_hash']:
        raise ValueError('Different support model')
    cfg = spec['training']
    model = upstream.training().DeepLabV3Wrapper(in_channels=cfg['input_channels'],out_channels=cfg['output_channels'])
    model.load_state_dict(torch.load(weights,map_location='cpu',weights_only=True))
    model.eval()
    prepare = transforms.Compose([transforms.Grayscale(),transforms.Resize(tuple(cfg['size'])),
                  transforms.ToTensor(),transforms.Normalize(mean=[0.5],std=[0.5])])
    with torch.no_grad():
        logits = model(prepare(Image.fromarray(image)).unsqueeze(0))[0,0]
        probability = torch.sigmoid(logits).numpy()
    return cv2.resize(probability,(image.shape[1],image.shape[0]),interpolation=cv2.INTER_LINEAR)


def prompt_sets(raw,filtered,seed,definition,functions):
    """Pair source and protected prompts through one common random permutation of background indices."""
    take = definition['count']
    threshold = definition['foreground']
    factor = definition['pool_factor']
    limit = take*factor
    sets = {}
    for k,values in [('unpruned',raw),('source',filtered)]:
        np.random.seed(seed)
        sets[k] = functions.sample_top_bottom_points(values,take,threshold,factor)
    fg = np.flatnonzero(filtered.ravel()>=threshold)
    bg = np.flatnonzero(filtered.ravel()<=(1-threshold))
    forbidden = ((raw>0.5)&(filtered==0)).ravel()
    # Legacy NumPy choice without replacement uses the front of a full random permutation.
    # Prove the replay against the upstream function on each field before trusting its paired extension.
    np.random.seed(seed)
    fg_pool = np.random.choice(fg,limit,replace=False) if len(fg)>limit else fg
    bg_order = np.random.permutation(bg) if len(bg)>limit else bg
    def spread(idx):
        coords = np.stack((idx%raw.shape[1],idx//raw.shape[1]),axis=1)
        return functions.sample_spread_points(coords,take)
    positive = spread(fg_pool)
    rng = np.random.get_state()
    for key,indices in [('source',bg_order),('protected',bg_order[~forbidden[bg_order]])]:
        np.random.set_state(rng)
        negative = spread(indices[:limit])
        pts = np.vstack([positive,negative])
        labels = np.array([1]*len(positive)+[0]*len(negative))
        if key=='source' and (not np.array_equal(sets[key][0],pts) or not np.array_equal(sets[key][1],labels)):
            raise ValueError('Cannot reproduce upstream sample before changing negative eligibility')
        sets[key] = pts,labels
    return sets,dict(positive_pool=len(fg),negative_pool=len(bg),excluded=int(forbidden[bg].sum()))


def predict(spec,inputs,out):
    from segment_anything import sam_model_registry, SamPredictor
    f = upstream.filters()
    image = np.load(inputs/'field.npy',allow_pickle=False)
    if image.ndim!=2 or image.dtype!=np.uint8 or hashlib.sha256(image.tobytes()).hexdigest()!=spec['image_hash']:
        raise ValueError('Only the registered clean image can be predicted')
    rgb = cv2.cvtColor(image,cv2.COLOR_GRAY2RGB)
    print('    Predicting coarse probabilities at native resolution',flush=True)
    raw = coarse(rgb,spec,Path(spec['weights']))
    if raw.shape!=image.shape or not np.isfinite(raw).all() or raw.min()<0 or raw.max()>1:
        raise ValueError('Invalid coarse probabilities')
    area = f.clean_pred_map(raw,min_area=spec['filters']['min_area'])
    filtered = f.filter_components_by_extent(area,f.EXTENT_X,f.EXTENT_Y)
    for k,z in [('coarse',raw),('area',area),('extent',filtered)]:
        np.save(out/(k+'.npy'),z,allow_pickle=False)
    decoder = spec['decoder']
    sets,pools = prompt_sets(raw,filtered,spec['seed'],decoder,f)
    model = sam_model_registry[decoder['model']](checkpoint=str(checkpoints.DEST/spec['checkpoints']['decoder']['file']))
    model.eval()
    print('    Computing shared SAM ViT-H embedding',flush=True)
    predictor = SamPredictor(model)
    prompts = {}
    with torch.no_grad():
        predictor.set_image(rgb)
        for k,(points,labels) in sets.items():
            print('    Decoding',k,'with',int(sum(labels)),'positive and',int(sum(1-labels)),'negative points',flush=True)
            masks,iou,_ = predictor.predict(point_coords=points,point_labels=labels,
                                           multimask_output=decoder['multimask_output'],return_logits=True)
            logits = masks[0].copy(order='C')
            if logits.shape!=image.shape or not np.isfinite(logits).all():
                raise ValueError('Invalid decoder output')
            binary = logits>model.mask_threshold
            # Compare the direct binary call to the raw-logit path from the same embedding.
            direct,_,_ = predictor.predict(point_coords=points,point_labels=labels,
                                          multimask_output=decoder['multimask_output'])
            if not np.array_equal(binary,direct[0]):
                raise ValueError('The recorded logits do not recover the published decoder output')
            np.save(out/(k+'.npy'),logits,allow_pickle=False)
            np.save(out/(k+'-mask.npy'),binary,allow_pickle=False)
            prompts[k] = dict(points=points.tolist(),labels=labels.tolist(),model_quality=float(iou[0]))
    return dict(pools=pools,prompts=prompts,mask_threshold=float(model.mask_threshold),
                image_hash=spec['image_hash'],state_hash=spec['state_hash'])


def main():
    start = time.process_time()
    inputs,out = [Path(k).resolve() for k in sys.argv[1:]]
    spec = json.loads((inputs/'input.json').read_text(encoding='utf-8'))
    initialize(spec,spec['seed'])
    if spec['action']=='fit':
        result = fit(spec,inputs,out)
    elif spec['action']=='predict':
        result = predict(spec,inputs,out)
    else:
        raise ValueError('Unsupported source task')
    result.update(cpu_seconds=time.process_time()-start,seed=spec['seed'],action=spec['action'])
    with (out/'model.json').open('x',encoding='utf-8') as handle:
        json.dump(result,handle,ensure_ascii=False,sort_keys=True,allow_nan=False)


if __name__=='__main__':
    main()
