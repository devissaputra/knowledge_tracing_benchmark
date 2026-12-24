"""Draft evaluation utilities. No real-data execution or holdout access."""
import numpy as np
import pandas as pd

KEYS = ["learner", "target_position"]
SEEDS = (42,43,44,45,46)
HORIZONS = (1,5,10,20,50)

def validated(frame):
    required = KEYS + ["skill","y","p"]
    if not set(required).issubset(frame.columns):
        raise ValueError("Missing prediction columns")
    f = frame[required].copy()
    if f.isna().any().any() or f.duplicated(KEYS).any() or f.empty:
        raise ValueError("Missing, duplicate or empty targets")
    if not f.y.isin([0,1]).all():
        raise ValueError("Invalid labels")
    if not np.isfinite(f.p).all() or not f.p.between(0,1).all():
        raise ValueError("Invalid probabilities")
    return f.sort_values(KEYS).reset_index(drop=True)

def aligned(reference, candidate):
    a,b = validated(reference),validated(candidate)
    for c in KEYS + ["skill","y"]:
        if not np.array_equal(a[c].to_numpy(),b[c].to_numpy()):
            raise ValueError("Target mismatch: "+c)
    return a,b

def paired_seed_brier(reference, candidates, repetitions=5000, seed=20261224):
    if set(candidates) != set(SEEDS):
        raise ValueError("Missing or unexpected neural seeds")
    if repetitions < 2:
        raise ValueError("Insufficient bootstrap draws")
    a = validated(reference)
    y = a.y.to_numpy()
    base = (a.p.to_numpy()-y)**2
    losses = []
    seed_differences = {}
    for s in SEEDS:
        _,b = aligned(a,candidates[s])
        loss = (b.p.to_numpy()-y)**2
        losses.append(loss)
        seed_differences[str(s)] = float(np.mean(loss-base))
    delta = np.mean(losses,axis=0)-base
    groups = pd.DataFrame({"learner":a.learner,"delta":delta}).groupby("learner").delta.agg(["sum","count"])
    sums,counts = groups["sum"].to_numpy(),groups["count"].to_numpy()
    if len(groups)<2:
        raise ValueError("Too few learners for cluster bootstrap")
    rng = np.random.default_rng(seed)
    draws = np.empty(repetitions)
    for i in range(repetitions):
        idx = rng.integers(0,len(groups),size=len(groups))
        draws[i] = sums[idx].sum()/counts[idx].sum()
    if not np.isfinite(draws).all():
        raise ValueError("Invalid bootstrap draws")
    return {"interaction_weighted_difference":float(delta.mean()),
            "learner_weighted_difference":float(np.mean(sums/counts)),
            "reference_brier":float(base.mean()),
            "candidate_mean_seed_brier":float(np.mean(losses)),
            "seed_differences":seed_differences,
            "bootstrap_95_interval":np.quantile(draws,[.025,.975]).tolist(),
            "bootstrap_repetitions":repetitions,
            "learners":len(groups),"targets":len(a),
            "interpretation":"Conditional on fitted models; positive favors reference; not ensemble prediction."}

def smoke():
    a = pd.DataFrame({"learner":["a","a","b"],"target_position":[1,2,1],
                      "skill":["x","y","x"],"y":[0,1,1],"p":[.2,.8,.8]})
    b = a.copy()
    b["p"]=[.4,.6,.6]
    out=paired_seed_brier(a,{s:b.iloc[::-1] for s in SEEDS},repetitions=20)
    if not np.isclose(out["interaction_weighted_difference"],.12):
        raise AssertionError("Incorrect Brier difference")
    for bad in [b.assign(p=float("nan")),b.iloc[:-1],pd.concat([b,b.iloc[:1]]),b.assign(y=0)]:
        try:
            aligned(a,bad)
        except ValueError:
            continue
        raise AssertionError("Invalid predictions accepted")
    print("Synthetic evaluation checks passed")

if __name__=="__main__":
    smoke()
