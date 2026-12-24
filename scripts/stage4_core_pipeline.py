"""Core integration scaffold. Deliberately accepts only built-in synthetic fixtures.
Real-data execution requires a separate reviewed entrypoint and frozen protocol.
"""
import json
import numpy as np
from matched_history_budget_2026 import frame, fit_logit
from stage4_gru import fit_candidate
from stage4_evaluation_checks import aligned, paired_seed_brier, validated, SEEDS, HORIZONS

def synthetic_rows(prefix):
    return [{"user_id":f"{prefix}-{i}","skill_ids":["x","y","x","y","x"],
             "grades":[i%2,1,i%2,0,1]} for i in range(4)]

def smoke():
    train,val,test=(synthetic_rows(p) for p in ("train","val","test"))
    vocab={"x":1,"y":2}
    canonical=None
    results={}
    for k in HORIZONS:
        tf,ef=frame(train,k),frame(test,k)
        predictions={}
        for name in ("window_count","ordered_logistic"):
            pred,diag=fit_logit(tf,ef,name)
            if diag["warnings"]:
                raise RuntimeError("Logistic convergence failure")
            predictions[name]=validated(pred)
        ref=predictions["ordered_logistic"]
        aligned(ref,predictions["window_count"])
        if canonical is None:canonical=ref
        else:aligned(canonical,ref)
        candidates={}
        for seed in SEEDS:
            pred,diag=fit_candidate(train,val,test,k,vocab,seed,epochs=1)
            aligned(ref,pred)
            candidates[seed]=pred
        results[str(k)]=paired_seed_brier(ref,candidates,repetitions=20)
        # Changing a target or later answer must not change its input features.
        altered=[dict(r,grades=list(r["grades"])) for r in test]
        altered[0]["grades"][2]=1-altered[0]["grades"][2]
        altered[0]["grades"][3]=1-altered[0]["grades"][3]
        if not frame(altered,k)[0].iloc[1].equals(ef[0].iloc[1]):
            raise AssertionError("Target/future leakage in logistic features")
    print(json.dumps({"status":"synthetic_only","windows":list(HORIZONS),
                      "neural_seeds":list(SEEDS),"configurations":35,
                      "real_data_evaluated":False},allow_nan=False))

if __name__=="__main__":
    smoke()
