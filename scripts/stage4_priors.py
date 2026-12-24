"""Train-only static priors; no real-data entrypoint."""
from collections import Counter
import pandas as pd
from stage4_evaluation_checks import validated

def predict_priors(train,test,alpha=1.0):
    if alpha<=0:raise ValueError("Smoothing must be positive")
    train_ids={str(r["user_id"]) for r in train}
    test_ids={str(r["user_id"]) for r in test}
    if train_ids & test_ids:raise ValueError("Learner overlap")
    counts=Counter();success=Counter()
    for r in train:
        if len(r["skill_ids"])!=len(r["grades"]):raise ValueError("Invalid sequence")
        for s,y in zip(r["skill_ids"],r["grades"]):
            if y not in (0,1):raise ValueError("Invalid outcome")
            counts[str(s)]+=1;success[str(s)]+=y
    n=sum(counts.values())
    if not n:raise ValueError("Empty training data")
    global_p=(sum(success.values())+alpha)/(n+2*alpha)
    g=[];s=[]
    for r in test:
        if len(r["skill_ids"])!=len(r["grades"]):raise ValueError("Invalid sequence")
        for t in range(1,len(r["grades"])):
            skill=str(r["skill_ids"][t]);y=r["grades"][t]
            key=(str(r["user_id"]),t,skill,y)
            g.append((*key,global_p))
            p=(success[skill]+alpha)/(counts[skill]+2*alpha) if counts[skill] else global_p
            s.append((*key,p))
    columns=["learner","target_position","skill","y","p"]
    return {"global_prior":validated(pd.DataFrame(g,columns=columns)),
            "skill_prior":validated(pd.DataFrame(s,columns=columns))}

def smoke():
    train=[{"user_id":"a","skill_ids":["x","x","y"],"grades":[1,1,0]}]
    test=[{"user_id":"b","skill_ids":["x","x","z"],"grades":[0,0,1]}]
    out=predict_priors(train,test)
    assert out["global_prior"].p.tolist()==[.6,.6]
    assert out["skill_prior"].p.tolist()==[.75,.6]
    altered=[dict(test[0],grades=[1,1,0])]
    assert out["skill_prior"].p.equals(predict_priors(train,altered)["skill_prior"].p)
    try:predict_priors(train,train)
    except ValueError:pass
    else:raise AssertionError("Overlap accepted")
    print("Prior baseline smoke tests passed")

if __name__=="__main__":smoke()
