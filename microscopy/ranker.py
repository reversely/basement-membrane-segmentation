"""Frozen simulation-only geometry retrieval. Splits are made before rendering."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from .sectioning import FEATURES, measure, pose, render, retrieve
from .virtual_section import reconstruct


def family(seed, count, test):
    rng = np.random.default_rng(seed)
    z,y,x = np.mgrid[-210:211:70,-150:151:5,-500:501:5]
    for i in range(count):
        phase = rng.uniform(0,6)
        wave = np.sin(y/rng.uniform(30,80)+phase)
        centre = wave*rng.uniform(8,28) + z*rng.uniform(-.45,.45)
        width = rng.uniform(45,110)+wave*rng.uniform(0,25)
        if test:
            centre += .0005*z*y
            width += 12*np.cos(y/22+phase)
        mask = np.abs(x-centre)<width/2
        yield str(i),reconstruct(mask,[70,5,5]).astype("f")


def experiment():
    model = None
    for test in (False,True):
        parents = dict(family(107 if test else 41,8 if test else 16,test))
        def cut(f,angle):
            return measure(render(f,[70,5,5],pose(angle,0,5)),5)
        bank = {k:[cut(f,a) for a in range(-60,61,5)] for k,f in parents.items()}
        features,labels,checks = [],[],[]
        for name,f in parents.items():
            for angle in (-17.5,7.5,22.5):
                target = cut(f,angle)
                ranking = retrieve(target,bank,"width",model)
                positive = next(r for r in ranking if r["source"]==name)
                if test:
                    checks.append(dict(parent=name,query=angle,baseline=positive.get("baseline_rank"),
                                       learned=positive.get("learned_rank")))
                    continue
                def mismatch(r):
                    predicted = bank[r["source"]][r["best"]["index"]]
                    return abs(np.mean(predicted["widths"])-np.mean(target["widths"]))
                negatives = [r for r in ranking if r!=positive and r["best"]["measured"]==21]
                for row in [positive]+sorted(negatives,key=mismatch)[:3]:
                    features.append(row["best"]["features"])
                    labels.append(int(row==positive))
        if not test:
            scaler = StandardScaler().fit(features)
            fit = LogisticRegression(C=1,random_state=41).fit(scaler.transform(features),labels)
            model = dict(mean=scaler.mean_.tolist(),scale=scaler.scale_.tolist(),
                         coef=fit.coef_[0].tolist(),intercept=float(fit.intercept_[0]),
                         features=FEATURES,training_pairs=len(labels),train_seed=41,test_seed=107)
    return dict(model=model,held_out=checks,top1={k:sum(r[k]==1 for r in checks) for k in ("baseline","learned")})
