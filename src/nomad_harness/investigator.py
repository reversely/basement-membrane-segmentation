"""One non-interactive, read-only investigator turn. Only the controller has side effects."""
import json
from pathlib import Path
import queue
import shutil
import subprocess
import tempfile
import threading
import time

import psutil

from .trial_control import stamp, write
from .valency import digest


def record(**fields):
    return dict(type='object',additionalProperties=False,properties=fields,required=list(fields))


def choice(values):
    return dict(type='string',enum=list(values))


def many(schema):
    return dict(type='array',items=schema)


string = dict(type='string')


def stop(process):
    if process.poll() is None:
        try:
            children = psutil.Process(process.pid).children(recursive=True)
        except psutil.NoSuchProcess:
            children = []
        for child in reversed(children):
            try:
                child.terminate()
            except psutil.NoSuchProcess:
                pass
        process.terminate()
        process.wait(timeout=10)


def review(directory,prompt,schema,limits,on_event):
    """No shell, network tools, plugins, workspace edits, subagents or tool-call retries."""
    executable = shutil.which('codex')
    if not executable:
        raise RuntimeError('Configure the authenticated Codex CLI')
    request = dict(schema=schema,instructions=prompt)
    directory.mkdir(parents=True,exist_ok=False)
    write(directory/'request.json',request)
    request_digest = digest(request)
    with tempfile.TemporaryDirectory(prefix='nomad-review-') as tmp:
        schema_file = Path(tmp)/'response.json'
        write(schema_file,schema)
        command = [executable,'exec','--skip-git-repo-check','--ignore-user-config','--ignore-rules',
                   '--ephemeral','--sandbox','read-only','--json','--output-schema',str(schema_file),
                   '--disable','shell_tool','--disable','unified_exec','--disable','plugins',
                   '--disable','multi_agent','--disable','multi_agent_v2','-c','web_search="disabled"',
                   '-c','model_reasoning_effort="low"','-']
        started = time.monotonic()
        deadline = started+limits['turn_seconds']
        outcome = dict(started=stamp(),request=request_digest,status='running')
        process = subprocess.Popen(command,cwd=tmp,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                   encoding='utf-8',errors='replace')
        inbox = queue.Queue()
        def read(pipe,channel):
            try:
                for line in pipe:
                    inbox.put((channel,line))
            finally:
                inbox.put((channel,None))
        readers = [threading.Thread(target=read,args=(pipe,c),daemon=True)
                   for c,pipe in enumerate((process.stdout,process.stderr))]
        for reader in readers:
            reader.start()
        messages,errors,events = [],[],[]
        def event(kind,**values):
            events.append(dict(at=stamp(),kind=kind,**values))
            write(directory/'events.json',events)
            on_event(kind,values)
        try:
            event('started',pid=process.pid,created=psutil.Process(process.pid).create_time())
            process.stdin.write(prompt)
            process.stdin.close()
            pending = {0,1}
            while pending:
                left = deadline-time.monotonic()
                if left<=0:
                    raise TimeoutError('Investigator reached its elapsed-time limit')
                try:
                    stream,line = inbox.get(timeout=min(1,left))
                except queue.Empty:
                    continue
                if line is None:
                    pending.remove(stream)
                    continue
                if stream:
                    errors.append(line.strip()[:500])
                    continue
                msg = json.loads(line)
                kind = msg['type']
                if kind=='thread.started':
                    event('thread',thread=msg['thread_id'])
                elif kind=='turn.started':
                    if any(e['kind']=='turn' for e in events):
                        raise ValueError('Only one turn is allowed per lease')
                    event('turn')
                elif kind.startswith('item.'):
                    item = msg['item']
                    if item['type'] not in ('agent_message','reasoning'):
                        raise RuntimeError('Out-of-scope investigator action '+item['type'])
                    if kind=='item.completed' and item['type']=='agent_message':
                        messages.append(item['text'])
                        if sum(map(len,messages))>limits['max_response_chars']:
                            raise ValueError('Oversize investigator response')
                elif kind=='turn.completed':
                    usage = msg['usage']
                    if 'usage' in outcome:
                        raise RuntimeError('Duplicate usage event')
                    outcome['usage'] = usage
                    event('usage',**usage)
                    if usage['output_tokens']>limits['max_output_tokens'] or usage['input_tokens']>limits['max_input_tokens']:
                        raise ValueError('Investigator exceeded the admitted token budget')
                elif kind in ('error','turn.failed'):
                    errors.append(str(msg.get('message',msg.get('error','Turn failed')))[:500])
            if process.wait(timeout=max(1,deadline-time.monotonic())) or 'usage' not in outcome or not messages:
                raise RuntimeError('Investigator did not finish. '+(' '.join(errors[-2:]))[:600])
            result = json.loads(messages[-1])
            if not isinstance(result,dict):
                raise ValueError('Expected a structured investigator answer')
            outcome.update(status='returned',response=result,response_digest=digest(result))
            return outcome
        except BaseException as exc:
            outcome.update(status='failed',error=str(exc)[:680])
            raise
        finally:
            stop(process)
            for r in readers:
                r.join(timeout=3)
            for stream in (process.stdin,process.stdout,process.stderr):
                stream.close()
            outcome.update(ended=stamp(),elapsed_seconds=time.monotonic()-started)
            write(directory/'response.json',outcome)
