"""Synthetic causal-prefix audit; no official data."""
import torch
import numpy as np
from stage4_gru import KeyedTargets
from stage4_neural_adapter import NeuralAdapter
from stage4_bkt import predict
from stage4_evaluation_checks import HORIZONS

def smoke():
    vocab={"x":1,"y":2}
    row={"user_id":"audit","skill_ids":["x","y","x","z","x","y"],"grades":[0,1,0,1,1,0]}
    for k in HORIZONS:
        base=KeyedTargets([row],k,vocab)
        for i in range(len(base)):
            t=i+1
            altered=dict(row,grades=[y if j<t else 1-y for j,y in enumerate(row["grades"])])
            other=KeyedTargets([altered],k,vocab)
            x,q,y,*key=base[i]; xx,qq,yy,*otherkey=other[i]
            assert torch.equal(x,xx) and q==qq and key==otherkey and y!=yy
            assert len(x)==min(t,k)
            for name in ("gru","dkt","sakt","akt_inspired"):
                torch.manual_seed(42)
                model=NeuralAdapter(name,vocab).eval()
                with torch.no_grad():
                    a=model(x[None,:],torch.tensor([q]),torch.tensor([len(x)]))
                    b=model(xx[None,:],torch.tensor([qq]),torch.tensor([len(xx)]))
                assert torch.equal(a,b)
            params=(.2,.1,.2,.1)
            a=predict([row],k,params);b=predict([altered],k,params)
            assert np.isclose(a.p.iloc[i],b.p.iloc[i])
    print("Synthetic target/future outcome invariance passed")
if __name__=="__main__":smoke()
