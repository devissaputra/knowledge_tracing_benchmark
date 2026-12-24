"""Draft BKT baseline. Shared parameters, independent skill states, no forgetting."""
import itertools
import numpy as np
import pandas as pd
from stage4_evaluation_checks import validated

def probability(history,skill,params):
    initial,learn,guess,slip=params
    mastery=initial
    for s,y in history:
        if s!=skill:continue
        a=mastery*((1-slip) if y else slip)
        b=(1-mastery)*(guess if y else (1-guess))
        mastery=a/(a+b)
        mastery+= (1-mastery)*learn
    return mastery*(1-slip)+(1-mastery)*guess

def predict(rows,k,params):
    if k<1 or len(params)!=4 or not all(0<x<1 for x in params) or params[2]+params[3]>=1:
        raise ValueError("Invalid BKT settings")
    records=[]
    for r in rows:
        skills=list(map(str,r["skill_ids"]));ys=r["grades"]
        if len(skills)!=len(ys) or any(y not in (0,1) for y in ys):
            raise ValueError("Invalid sequence")
        for t in range(1,len(ys)):
            history=zip(skills[max(0,t-k):t],ys[max(0,t-k):t])
            records.append((str(r["user_id"]),t,skills[t],ys[t],probability(history,skills[t],params)))
    return validated(pd.DataFrame(records,columns=["learner","target_position","skill","y","p"]))

def select(train,val,k):
    # Candidate grid fixed before holdout; validation selection, not EM fitting.
    if {str(r["user_id"]) for r in train}&{str(r["user_id"]) for r in val}:
        raise ValueError("Learner overlap")
    best=None
    for params in itertools.product((.1,.3,.5),(.05,.15,.3),(.1,.2,.3),(.05,.15,.25)):
        f=predict(val,k,params)
        score=float(np.mean((f.p-f.y)**2))
        candidate=(score,params)
        if best is None or candidate<best:best=candidate
    return best[1],{"validation_brier":best[0],"grid_size":81,"selection":"validation only; no train-fitted parameters"}

def smoke():
    params=(.2,.1,.2,.1)
    assert np.isclose(probability([], "x",params),.34)
    assert probability([("x",1)],"x",params)>.34
    assert np.isclose(probability([("y",1)],"x",params),.34)
    rows=[{"user_id":"a","skill_ids":["x","x","x"],"grades":[1,0,1]}]
    a=predict(rows,1,params)
    b=predict([dict(rows[0],grades=[1,1,0])],1,params)
    assert a.p.iloc[0]==b.p.iloc[0]
    print("BKT smoke tests passed")

if __name__=="__main__":smoke()
