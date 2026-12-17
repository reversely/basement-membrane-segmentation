"""A bounded local VLM requests one diagnostic cut. It cannot write numerical evidence."""
import base64
import io
import json
import urllib.request

import numpy as np
from PIL import Image

MODEL = "qwen3-vl:2b"
TOOLS = {
    "refine_left": (-2.5,0,"Does a smaller angle improve the median width residual?"),
    "refine_right": (2.5,0,"Does a larger angle improve the median width residual?"),
    "challenge_depth": (0,35,"Does half a nominal cut step change coverage or apparent interruption?"),
}


def request(target, first, second, picture, model=MODEL):
    frame = Image.fromarray(picture)
    frame.thumbnail((256,256))
    out = io.BytesIO()
    frame.save(out,"PNG")
    schema = dict(type="object",properties=dict(
        action=dict(type="string",enum=list(TOOLS)),
        source=dict(type="string",enum=[first["name"],second["name"]]),
        expected=dict(type="string",enum=["coverage changes","width error decreases","gap overlap changes"])),
        required=["action","source","expected"])
    task = ("Choose a discriminating follow-up for this TEM mask profile and two serial analogues. "
            "Image panels are acquired, predicted A, predicted B. Width errors are nm. "
            "Test pose sensitivity or depth sensitivity. Do not assume same tissue. "
            f"Target {target['kind']}. A {first}. B {second}. Options {list(TOOLS)}. Reply with JSON only.")
    payload = dict(model=model,stream=False,format=schema,raw=True,
                   images=[base64.b64encode(out.getvalue()).decode()],
                   prompt="<|im_start|>user\n[img-0]"+task+"<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n",
                   options=dict(temperature=0,seed=107,num_ctx=2048,num_predict=96))
    req = urllib.request.Request("http://127.0.0.1:11434/api/generate",json.dumps(payload).encode())
    with urllib.request.urlopen(req,timeout=60) as response:
        data = json.load(response)
    choice = json.loads(data["response"])
    for name,spec in schema["properties"].items():
        if choice.get(name) not in spec["enum"]:
            raise ValueError("Invalid agent action")
    return dict(model=model,choice=choice,request=task,usage={k:data.get(k) for k in
                ("prompt_eval_count","eval_count","total_duration","load_duration")})
