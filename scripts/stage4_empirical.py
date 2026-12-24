"""Guarded empirical runner; refuses execution without a frozen approval record."""
import json
from stage4_core_pipeline import synthetic_rows
from matched_history_budget_2026 import frame,fit_logit
from stage4_neural_train import fit_candidate
from stage4_priors import predict_priors
from stage4_bkt import select,predict
from stage4_metrics import metrics
from stage4_evaluation_checks import aligned,validated,SEEDS,HORIZONS

def evaluate(train,val,test,vocab,epochs):
    from stage4_evaluation_checks import paired_seed_brier
    import time,platform
    primary=None
    diagnostics={}
    started=time.monotonic()
    results={}
    canonical=None
    for k in HORIZONS:
        tf,ef=frame(train,k),frame(test,k)
        predictions=predict_priors(train,test)
        for name in ("window_count","ordered_logistic"):
            p,d=fit_logit(tf,ef,name)
            if d["warnings"]:raise RuntimeError("Logistic convergence warning")
            predictions[name]=validated(p)
            diagnostics[f"{k}:{name}"]=d
        params,bd=select(train,val,k)
        diagnostics[f"{k}:bkt"]={**bd,"parameters":list(params)}
        predictions["bkt"]=predict(test,k,params)
        for name in ("gru","dkt","sakt","akt_inspired"):
            for seed in SEEDS:
                start=time.monotonic()
                p,d=fit_candidate(train,val,test,k,vocab,seed,epochs=epochs,architecture=name)
                diagnostics[f"{k}:{name}:{seed}"]={**d,"seconds":time.monotonic()-start}
                predictions[f"{name}:{seed}"]=p
        ref=predictions["ordered_logistic"]
        if k==20:primary=paired_seed_brier(ref,{s:predictions[f"gru:{s}"] for s in SEEDS})
        if canonical is None:canonical=ref
        else:aligned(canonical,ref)
        for name,p in predictions.items():
            aligned(ref,p)
            results[f"{k}:{name}"]=metrics(p)
    assert len(results)==125
    return {"metrics":results,"primary":primary,"diagnostics":diagnostics,"elapsed_seconds":time.monotonic()-started,"platform":platform.platform()}

def main():
    import argparse,hashlib
    from pathlib import Path
    from stage4_data_prepare import prepare
    p=argparse.ArgumentParser()
    p.add_argument("--csv",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    approval=root/"STAGE4_APPROVAL.json"
    protocol=root/"STAGE4_PROTOCOL_FROZEN.md"
    if not approval.is_file() or not protocol.is_file():
        raise SystemExit("Blocked: frozen protocol and author approval required")
    record=json.loads(approval.read_text())
    if record.get("author_approved") is not True or record.get("historical_audit_complete") is not True or record.get("protocol_sha256")!=hashlib.sha256(protocol.read_bytes()).hexdigest():
        raise SystemExit("Blocked: approval or protocol fingerprint invalid")
    if a.output.exists():raise SystemExit("Refusing to overwrite results")
    train,val,test,vocab,evidence=prepare(a.csv)
    result=evaluate(train,val,test,vocab,12)
    result.update({"status":"empirical","protocol_sha256":record["protocol_sha256"],"cohort":evidence})
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("x") as f:json.dump(result,f,indent=2,allow_nan=False)
if __name__=="__main__":main()
