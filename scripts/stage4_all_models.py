"""Synthetic integration only; no official-data entrypoint."""
import json
from stage4_core_pipeline import synthetic_rows
from matched_history_budget_2026 import frame,fit_logit
from stage4_neural_train import fit_candidate
from stage4_priors import predict_priors
from stage4_bkt import select,predict
from stage4_metrics import metrics
from stage4_evaluation_checks import aligned,validated,SEEDS,HORIZONS

def smoke():
    train,val,test=(synthetic_rows(p) for p in ("train","val","test"))
    vocab={"x":1,"y":2}
    results={}
    canonical=None
    for k in HORIZONS:
        tf,ef=frame(train,k),frame(test,k)
        predictions=predict_priors(train,test)
        for name in ("window_count","ordered_logistic"):
            p,d=fit_logit(tf,ef,name)
            if d["warnings"]:raise RuntimeError("Logistic convergence warning")
            predictions[name]=validated(p)
        params,_=select(train,val,k)
        predictions["bkt"]=predict(test,k,params)
        for name in ("gru","dkt","sakt","akt_inspired"):
            for seed in SEEDS:
                p,_=fit_candidate(train,val,test,k,vocab,seed,epochs=1,architecture=name)
                predictions[f"{name}:{seed}"]=p
        ref=predictions["ordered_logistic"]
        if canonical is None:canonical=ref
        else:aligned(canonical,ref)
        for name,p in predictions.items():
            aligned(ref,p)
            results[f"{k}:{name}"]=metrics(p)
    assert len(results)==125
    print(json.dumps({"status":"synthetic_only","configurations":len(results),"real_data_evaluated":False},allow_nan=False))
if __name__=="__main__":smoke()
