"""Fetch the pretrained weights named by the reviewed model definitions and verify identity."""
import hashlib
import json
import os
from pathlib import Path
import tempfile
from urllib.parse import urlparse
from urllib.request import urlopen

from upstream import HERE, ROOT, filters


CACHE = ROOT/'.nomad'/'references'/'torch'
DEST = CACHE/'checkpoints'


def manifest():
    from torchvision.models.segmentation import DeepLabV3_ResNet50_Weights
    return {'coarse':DeepLabV3_ResNet50_Weights.DEFAULT.url,
            'decoder':'https://dl.fbaipublicfiles.com/segment_anything/'+Path(filters().SAM_CHECKPOINT).name}


def fetch(url,path):
    """Check complete HTTPS objects against their published S3 entity tags before committing them."""
    with urlopen(url,timeout=90) as response, tempfile.NamedTemporaryFile(
            dir=path.parent,suffix='.partial',delete_on_close=False) as out:
        total = int(response.headers['Content-Length'])
        tag = response.headers['ETag'].strip('"')
        expected,_,pieces = tag.partition('-')
        # Both checkpoint hosts use 8 MiB S3 multipart uploads.
        chunk_size = 8*1024**2
        count = int(pieces) if pieces else 1
        if pieces and (total+chunk_size-1)//chunk_size!=count:
            raise ValueError('Unknown S3 multipart geometry')
        part_digests = []
        for n in range(count):
            block = response.read(min(total-out.tell(),chunk_size) if pieces else total)
            part_digests.append(hashlib.md5(block,usedforsecurity=False).digest())
            out.write(block)
            if n%32==0:
                print(f'{path.name}  {out.tell()/total:.1%}',flush=True)
        actual = (hashlib.md5(b''.join(part_digests),usedforsecurity=False).hexdigest()
                  if pieces else part_digests[0].hex())
        if expected!=actual or out.tell()!=total or response.read(1):
            raise ValueError('Checkpoint length or S3 entity tag mismatch')
        out.close()
        print('Verified',tag,flush=True)
        with open(out.name,'rb') as stream:
            value = hashlib.file_digest(stream,'sha256').hexdigest()
        with (HERE/'checkpoints.json').open(encoding='utf-8') as f:
            pinned = {v['url']:v for v in json.load(f).values()}
        if pinned[url]['sha256']!=value or pinned[url]['bytes']!=total or pinned[url]['file']!=path.name:
            raise ValueError('Pinned model bytes changed')
        os.replace(out.name,path)


def check(url,download):
    name = Path(urlparse(url).path).name
    path = DEST/name
    if not path.exists() and download:
        DEST.mkdir(exist_ok=True,parents=True)
        print('Fetching',name,'from',url,flush=True)
        fetch(url,path)
    if not path.is_file() or path.is_symlink():
        raise ValueError('Missing checkpoint '+name)
    with path.open('rb') as stream:
        value = hashlib.file_digest(stream,'sha256').hexdigest()
    return dict(file=name,sha256=value,bytes=path.stat().st_size,url=url)


def verify(download=False):
    import torch
    torch.hub.set_dir(str(CACHE))
    received = {k:check(url,download) for k,url in manifest().items()}
    if received!=json.loads((HERE/'checkpoints.json').read_text(encoding='utf-8')):
        raise ValueError('Checkpoint revision changed')
    print(json.dumps(received,indent=2),flush=True)
    return received
