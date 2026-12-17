"""Trusted one-lease host. Only the isolated numeric child imports an authorized revision."""
import json
import os
from pathlib import Path
import sys
import time
import traceback

from .study_runtime import atomic


def execute(root, config, request, runtime, observe):
    if request['role'] == 'observe':
        from .study_assessment import observation
        return observation(config, root, **request['arguments'])
    if request['role'] == 'inspect':
        from .study_inspection import execute as inspect
        return inspect(config,root,request,runtime=runtime,observe=observe,
                       progress=lambda *v:print('Feature extraction', *v, flush=True))
    from .study_dispatch import execute as numerical
    return numerical(config, root, request, runtime=runtime, observe=observe,
                     progress=lambda *v:print('Feature extraction', *v, flush=True))


def main(folder):
    from .study_roles import seal, verify
    message = json.loads((folder/'request.json').read_text(encoding='utf-8'))
    verify(message)
    if (folder.name != message['fence'] or folder.parent.name != 'staging'
            or sys.stdin.readline().strip() != message['receipt']):
        raise ValueError('Controller did not release this lease')
    started = time.monotonic()
    external = []
    def observe(usage):
        external.append({k:v for k,v in usage.items() if k != 'log'})
    try:
        result = execute(folder.parent.parent, message['config'], message['request'], message['runtime'], observe)
        verify(result)
        response = dict(result=result, error=None)
    except Exception as exc:
        traceback.print_exc()
        response = dict(error=f'{type(exc).__name__}: {exc}'[:1800], result=None)
    envelope = seal(dict(pid=os.getpid(), request=message['receipt'], fence=message['fence'],
                         cpu_seconds=time.process_time()+sum(r['cpu_seconds'] for r in external),
                         seconds=time.monotonic()-started, operations=external, **response))
    atomic(folder/'response.json', envelope)
    return int(response['error'] is not None)


if __name__ == '__main__':
    raise SystemExit(main(Path(sys.argv[1]).resolve(strict=True)))
