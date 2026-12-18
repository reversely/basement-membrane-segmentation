"""Load the specific reviewed upstream functions without running either CLI entry point."""
import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT/'.nomad'/'references'/'CoFi'
REFERENCE = json.loads((HERE/'reference.json').read_text(encoding='utf-8'))


def checked_source(filename):
    if not (LOCAL/'.git').is_dir():
        subprocess.run(['git','clone','--no-checkout',REFERENCE['repository'],LOCAL],check=True)
    blob = subprocess.check_output(['git','-C',LOCAL,'show',REFERENCE['revision']+':'+filename])
    if hashlib.sha256(blob).hexdigest()!=REFERENCE['files'][filename]:
        raise ValueError('CoFi source mismatch for '+filename)
    return blob.decode('utf-8')


def filters():
    import numpy as np
    from skimage.measure import label, regionprops
    module = ast.parse(checked_source('inference.py'))
    defs = [n for n in module.body if isinstance(n,ast.FunctionDef) and n.name!='main']
    declarations = [n for n in module.body if isinstance(n,ast.Assign) and
                    n.targets[0].id in ('NUM_POINTS','EXTENT_X','EXTENT_Y','SIZE','SAM_CHECKPOINT')]
    namespace = dict(np=np,label=label,regionprops=regionprops)
    exec(compile(ast.Module(body=declarations+defs,type_ignores=[]),'CoFi/inference.py','exec'),namespace)
    return SimpleNamespace(**{k:v for k,v in namespace.items() if not k.startswith('_')})


def training():
    os.environ['NO_ALBUMENTATIONS_UPDATE'] = '1'
    namespace = dict(__name__='cofi_model')
    exec(compile(checked_source('model.py'),'CoFi/model.py','exec'),namespace)
    return SimpleNamespace(**{k:v for k,v in namespace.items() if not k.startswith('_')})


def verify():
    for name in REFERENCE['files']:
        checked_source(name)
    f = filters()
    model = training()
    from segment_anything import sam_model_registry
    from torchvision.models.segmentation import DeepLabV3_ResNet50_Weights
    print('Verified CoFi revision',REFERENCE['revision'])
    print(model.DeepLabV3Wrapper.__name__,DeepLabV3_ResNet50_Weights.DEFAULT.url,f.SIZE)
    print(sam_model_registry['vit_h'].__name__,f.SAM_CHECKPOINT)
    print(f.NUM_POINTS,'points per class. Minimum extent',f.EXTENT_X,f.EXTENT_Y)
