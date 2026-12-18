"""Pure prediction process. Input is a context packet, never the acquired target."""
import io
import json
import sys

import numpy as np

Y = np.arange(-100,101,10)
X = np.arange(-400,401,5)
U = np.flatnonzero(abs(Y)<=20)
C = np.flatnonzero(abs(Y)>=50)
ROI = abs(X)<=200


def intercept(row):
    if not np.isfinite(row).all():
        return None
    mask = row>=.5
    edges = np.flatnonzero(np.diff(mask))
    if len(edges)!=2 or mask[0] or mask[-1]:
        return None
    return (X[edges]+2.5).tolist()


def rank(context,descriptors,parents):
    """Fit only one transverse translation. Keep the best C pose of each parent."""
    available = np.array([i for i in C if context[i] is not None],int)
    if any(sum(Y[available]*side>0)<2 for side in (-1,1)):
        return [],"Insufficient native flanks"
    scores = []
    for idx,ref in enumerate(descriptors):
        common = [i for i in available if ref[i] is not None]
        if any(sum(Y[common]*side>0)<2 for side in (-1,1)):
            continue
        delta = np.subtract([context[i] for i in common],[ref[i] for i in common])
        shift = int(np.clip(np.round(np.median(delta)/5),-30,30))
        distance = np.mean(abs(delta-shift*5))+50*(1-len(common)/len(available))
        scores.append((float(distance),parents[idx],idx,shift,len(common)))
    winners = {}
    for error,parent,idx,shift,count in sorted(scores):
        if parent not in winners:
            winners[parent] = dict(index=idx,parent=parent,distance=error,shift=shift*5,
                                   common=count,ties=[],weight=0.)
        elif error==winners[parent]["distance"]:
            winners[parent]["ties"].append(idx)
    result = list(winners.values())
    chosen = result[:3]
    weights = np.exp([-r["distance"]/35 for r in chosen])
    for row,w in zip(chosen,weights):
        row["weight"] = float(w/weights.sum())
    return result,None if chosen else "No reference with both flanks"


def agreement(ranking,images):
    if not ranking:
        return None
    # Do not drop a difficult pose or redistribute its weight after viewing U.
    output = np.zeros((len(U),int(ROI.sum())))
    for row in ranking[:3]:
        shift = row["shift"]//5
        values = images[row["index"]][U][:,np.flatnonzero(ROI)-shift]
        if not np.isfinite(values).all():
            return None
        output += row["weight"]*values
    return output.round(6).tolist()


def continuation(context):
    left = [i for i in C if i<10 and context[i] is not None]
    right = [i for i in C if i>10 and context[i] is not None]
    if min(len(left),len(right))<2:
        return None
    a,b = left[-1],right[0]
    lo,hi = np.array([np.interp(U,[a,b],[context[a][k],context[b][k]]) for k in (0,1)])
    return ((X[ROI]>=lo[:,None]) & (X[ROI]<hi[:,None])).astype(int).tolist()


def predict(contexts,metadata,images):
    descriptors = [{int(i):intercept(image[i]) for i in C} for image in images]
    parents = [item["parent"] for item in metadata]
    output = []
    for context in contexts:
        if len(context)!=len(Y) or any(context[i] is not None for i in range(len(Y)) if i not in C):
            raise ValueError("Target or guard rows in context")
        record = dict(linear=continuation(context))
        for mode in ("geometry","tem"):
            pool = [i for i,r in enumerate(metadata) if r["kind"]==mode]
            ranking,reason = rank(context,[descriptors[i] for i in pool],[parents[i] for i in pool])
            for row in ranking:
                row["index"] = pool[row["index"]]
                row["ties"] = [pool[idx] for idx in row["ties"]]
            values = agreement(ranking,images)
            record[mode] = dict(ranking=ranking,agreement=values,
                                reason=reason or ("Unsupported projection in target" if values is None else None))
        output.append(record)
    return output


if __name__=="__main__":
    with np.load(io.BytesIO(sys.stdin.buffer.read()),allow_pickle=False) as packet:
        results = predict(json.loads(str(packet["contexts"])),json.loads(str(packet["metadata"])),packet["images"])
    print(json.dumps(results,allow_nan=False,separators=(",",":")))
