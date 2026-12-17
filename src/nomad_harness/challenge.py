"""The organizer's source document and reference figure are separate from the sampled study."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .data import MANIFEST, MARKED, ROOT
from .download import download


SOURCE = json.loads((ROOT/'config/challenge.json').read_text(encoding='utf-8'))


def verified(path,role):
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest()!=SOURCE[role]['sha256']:
        raise ValueError('The challenge '+role+' differs from the recorded NOMAD upload.')
    return content


def fetch(folder):
    """Only publish the unmodified source when its digest agrees with the reviewed upload."""
    folder = Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=folder,prefix='challenge-') as working:
        for role in ('document','figure'):
            spec = SOURCE[role]
            path = folder/spec['path']
            if path.is_file():
                verified(path,role)
                continue
            candidate = Path(working)/spec['path']
            download(SOURCE['raw']+spec['remote'],candidate)
            verified(candidate,role)
            candidate.replace(path)


def document(folder):
    text = verified(folder/SOURCE['document']['path'],'document').decode('utf-8')
    verified(folder/SOURCE['figure']['path'],'figure')
    fields = [dict(field=k,pitch_x=v['image']['axis_j_step_nm'],pitch_y=v['image']['axis_i_step_nm'],
                   region=v['group'],marked=k in MARKED) for k,v in sorted(MANIFEST['fields'].items())]
    return dict(source=SOURCE,markdown=text,study=dict(source=MANIFEST['source'],shape=MANIFEST['shape_yx'],
                fields=fields))
