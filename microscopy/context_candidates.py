"""Reproduce the original W-selected bands before handing over a censored field.

There is no drawing or reference bank in the input or output. Only this data
reader loads the clean acquisition. Candidate generation sees allowed rows.
"""
from io import BytesIO
import json
from pathlib import Path
import sys
import time

import numpy as np

from . import acquire, conditional, images, interplane_inputs as inputs


def generate(root, request):
    field,pitch = request['field'],request['pitch']
    if set(request)!={'field','array','pitch','shape','fold','extent','W','stations'}:
        raise ValueError('The selector needs an acquisition identity and context settings only')
    h,w = request['shape']
    record = dict(name=field,array=request['array'],height=h,width=w)
    if (request['W']!=acquire.MODEL or request['fold']!=inputs.group(record)
            or request['stations']!=conditional.Y.tolist() or not np.array_equal(inputs.Y,conditional.Y)
            or not np.array_equal(conditional.U,np.flatnonzero(inputs.HIDDEN))):
        raise ValueError('Different native localizer, acquisition group or sampling geometry')
    raw = inputs.plane(root,record)
    centres,hidden = inputs.design(raw.shape,pitch)
    safe = inputs.censor(raw,hidden)
    del raw
    sites,footprint = inputs.contexts(safe,pitch,request['fold'],request['extent'],limit=len(centres))
    if (images.digest(safe)!=footprint['censored'] or centres!=footprint['centres']
            or np.flatnonzero(hidden).tolist()!=footprint['withheld']
            or len({s['y'] for s in sites})!=len(sites) or len(sites)!=footprint['eligible']):
        raise ValueError('Unexpected censoring footprint or multiple winners in one band')
    for site in sites:
        if (site['y'] not in centres or hidden[np.asarray(site['rows'])[site['stations']]].any()
                or not hidden[np.asarray(site['rows'])[conditional.U]].all()
                or any(site['context'][i] is not None for i in conditional.U)):
            raise ValueError('The ranking inputs would identify a target row')
    # Preserve the full W map for the same independent flank calculation as the
    # depth readouts. contexts returns just each winning scalar.
    scores = acquire.predict(safe,pitch[0],[request['fold']])
    return safe,scores,dict(sites=sites,footprint=footprint)


if __name__=='__main__':
    root = Path(sys.argv[1]).resolve(strict=True)
    safe,scores,record = generate(root,json.load(sys.stdin))
    # The pipe has no stable seek position. Finalize the ZIP directory before
    # transferring the binary packet to the scoring environment.
    with BytesIO() as packet:
        np.savez(packet,image=safe,scores=scores,record=json.dumps(record,allow_nan=False),
                 cpu_seconds=time.process_time())
        sys.stdout.buffer.write(packet.getbuffer())
