"""Mechanism audit on native drawings. These observations are never model scores."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from skimage.measure import label, regionprops

import upstream

sys.path.insert(0,str(upstream.ROOT/'src'))
from nomad_harness.data import MARKED, study_field


def summarize(drawing,pitch,options):
    f = upstream.filters()
    area = f.clean_pred_map(drawing,min_area=options['min_area'])
    extent = f.filter_components_by_extent(area,f.EXTENT_X,f.EXTENT_Y)
    sizes = []
    # Verify the actual exported mask against individual components, including the OR condition.
    for r in regionprops(label(drawing)):
        height,width = np.subtract(r.bbox[2:],r.bbox[:2])
        status = ('area' if r.area<options['min_area'] else
                  'extent' if width<f.EXTENT_X and height<f.EXTENT_Y else 'survived')
        p = tuple(r.coords.T)
        if (not np.all(area[p]==(status!='area')) or not np.all(extent[p]==(status=='survived'))):
            raise ValueError('Upstream rule and component accounting differ')
        sizes.append(dict(pixels=int(r.area),width=int(width),height=int(height),stage=status))
    n = int(drawing.sum())
    kept = int(extent.sum())
    if (sum(r['pixels'] for r in sizes)!=n or not n
            or np.any(extent & ~area) or np.any(area & ~drawing)):
        raise ValueError('Drawing audit does not conserve marked area')
    return dict(pitch_nm=pitch,extent_um=pitch*f.EXTENT_X/1000,min_area_um2=pitch**2*options['min_area']/1e6,
                components=sizes,before=len(sizes),after_area=sum(r['stage']!='area' for r in sizes),
                after_extent=sum(r['stage']=='survived' for r in sizes),painted=n,
                lost_area=n-int(area.sum()),lost_extent=int(area.sum())-kept,kept=kept,
                fraction_removed=(n-kept)/n,drawing_sha256=hashlib.sha256(drawing.tobytes()).hexdigest())


def run(registration,destination):
    spec = json.loads(Path(registration).read_text(encoding='utf-8'))
    if spec['reference']!=upstream.REFERENCE:
        raise ValueError('Changed reference')
    for file,h in spec['audit_sources'].items():
        if hashlib.sha256((upstream.HERE/file).read_text(encoding='utf-8').encode()).hexdigest()!=h:
            raise ValueError('Changed audit source '+file)
    cfg = upstream.ROOT/'.nomad'/spec['study']/'config.json'
    config = json.loads(cfg.read_text(encoding='utf-8'))
    fields = {}
    for field,meta in sorted(MARKED.items()):
        _,drawing,pitch = study_field(field,Path(config['data_root']))
        row = summarize(drawing,pitch,spec['filters'])
        fields[field] = dict(row,region=meta['group'])
        print(f"{field} {row['before']} components to {row['after_extent']}, "
              f"removed {row['fraction_removed']:.2%} of annotation",flush=True)
    with Path(destination).open('x',encoding='utf-8') as f:
        json.dump(fields,f,allow_nan=False,sort_keys=True)
