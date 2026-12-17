"""Independent synthetic interruption review. No project, agent or drawing inputs."""
import json

import numpy as np

from . import ranker, search, sectioning as op, virtual_section

SPACING = [70,5,5]


def fixture(i):
    z,y,x = np.mgrid[-210:211:70,-150:151:5,-500:501:5]
    continuous = i%2==0
    radius = 10+5*(i//2)
    half_width = 8+5*((i*3)%4)
    # A continuous fold moves laterally between faces. The signed-distance
    # approximation may split it in the interpolated midplane. Apertures are
    # missing on every face. The independent truth comes from the generator.
    bend = np.clip((radius+20-np.abs(y))/20,0,1)
    centre = np.where(z<=0,-30,30)*bend if continuous else 0
    mask = abs(x-centre)<half_width
    if not continuous:
        mask &= abs(y)>radius
    faces = [dict(name=str(j),supported=True,z=(j-3)*70) for j in range(len(mask))]
    return dict(spacing=SPACING,faces=faces),mask,continuous


def review(model):
    poses = [op.pose(angle=a,depth=35) for a in (-5,0,5)]
    bank,serial,queries,truth = {},{},{},{}
    for i in range(12):
        name = f"P{i:02}"
        source,masks,continuous = fixture(i)
        field = virtual_section.reconstruct(masks,SPACING)
        def profile(p):
            return op.measure(op.render(field,SPACING,p),p["pixel"])
        queries[name] = profile(op.pose(angle=2.5,depth=35))
        bank[name] = [profile(p) for p in poses]
        serial[name] = [search.support(source,masks,m,p) for m,p in zip(bank[name],poses)]
        truth[name] = continuous
    cases = []
    for name,target in queries.items():
        if not target["gaps"]:
            continue
        ranking = op.retrieve(target,bank,"gap",model)
        links,trials = [],{}
        for row in ranking:
            patch = row["source"]
            ties = {serial[patch][k]["status"] for k in row["ties"]}
            links.append(dict(name=patch,baseline=row.get("baseline_rank"),learned=row.get("learned_rank"),
                              best=patch,serial=next(iter(ties)) if len(ties)==1 else "unresolved"))
            trials[patch] = dict(metric=row["best"])
        observation = dict(name=name,id=name,kind="gap",separation=len(target["gaps"])*10)
        cases.append(search.summarize(observation,dict(id=name),links,trials,dict(status="offline"),None))
    result = search.order_review(cases)
    result.pop("reason")
    result.pop("outcomes")
    positives = sum(truth[r["name"]] for r in cases)
    result["recall"] = {k:sum(truth[name] for name in order[:result["budget"]])/positives
                        if positives else None for k,order in result["orders"].items() if k!="refined"}
    result["orders"].pop("refined")
    result.update(continuous=truth,positives=positives,eligible=len(cases),source_poses=poses,
                  query=op.pose(angle=2.5,depth=35),cases=cases,
                  evidence={k:[r["status"] for r in v] for k,v in serial.items()})
    return result


if __name__=="__main__":
    print(json.dumps(review(ranker.experiment()["model"]),indent=2))
