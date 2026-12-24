"""Secondary descriptive metrics; no real-data access."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from stage4_evaluation_checks import validated

def metrics(predictions, bins=10):
    if not isinstance(bins,int) or bins<2:
        raise ValueError("Invalid bin count")
    f=validated(predictions)
    y=f.y.to_numpy(dtype=float)
    p=f.p.to_numpy(dtype=float)
    clipped=np.clip(p,1e-15,1-1e-15)
    loss=(p-y)**2
    groups=pd.DataFrame({"learner":f.learner,"loss":loss}).groupby("learner").loss.mean()
    index=np.minimum((p*bins).astype(int),bins-1)
    calibration=[]
    for b in range(bins):
        mask=index==b
        n=int(mask.sum())
        calibration.append({"lower":b/bins,"upper":(b+1)/bins,"n":n,
                            "mean_prediction":float(p[mask].mean()) if n else None,
                            "observed_rate":float(y[mask].mean()) if n else None})
    ece=sum(b["n"]*abs(b["mean_prediction"]-b["observed_rate"]) for b in calibration if b["n"])/len(y)
    return {"n":len(y),"learners":len(groups),"brier":float(loss.mean()),
            "learner_weighted_brier":float(groups.mean()),
            "roc_auc":float(roc_auc_score(y,p)) if len(np.unique(y))==2 else None,
            "log_loss":float(-np.mean(y*np.log(clipped)+(1-y)*np.log1p(-clipped))),
            "ece_equal_width":float(ece),"calibration_bins":calibration,
            "log_loss_clip":1e-15,"auc_undefined_reason":"single outcome class" if len(np.unique(y))<2 else None}

def smoke():
    f=pd.DataFrame({"learner":["a","a","b","b"],"target_position":[1,2,1,2],
                    "skill":["x"]*4,"y":[0,1,0,1],"p":[0.,1.,0.,1.]})
    a=metrics(f)
    assert a["brier"]==0 and a["roc_auc"]==1 and a["ece_equal_width"]==0
    b=metrics(f.assign(p=.5))
    assert np.isclose(b["brier"],.25) and np.isclose(b["log_loss"],np.log(2))
    assert b["roc_auc"]==.5 and b["ece_equal_width"]==0
    assert metrics(f.assign(y=1))["roc_auc"] is None
    assert sum(x["n"] for x in a["calibration_bins"])==4
    print("Secondary metric smoke tests passed")

if __name__=="__main__":
    smoke()
