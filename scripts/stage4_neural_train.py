"""Common neural training candidate; synthetic development only until protocol freeze."""
import copy
import random
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader
from matched_history_budget_2026 import HistoryTargets, WindowGRU, collate
from stage4_neural_adapter import NeuralAdapter
from stage4_evaluation_checks import validated, SEEDS, HORIZONS

class KeyedTargets(HistoryTargets):
    def __getitem__(self,i):
        x,q,y=super().__getitem__(i)
        ri,t=self.index[i]
        _,_,uid,skills=self.data[ri]
        return x,q,y,str(uid),int(t),str(skills[t])

def keyed_collate(batch):
    x,q,y,lengths=collate([b[:3] for b in batch])
    return x,q,y,lengths,[b[3:] for b in batch]

def fit_candidate(train,val,test,k,vocab,seed,epochs=12,architecture='gru'):
    if seed not in SEEDS or k not in HORIZONS or epochs<1:
        raise ValueError("Unexpected seed, horizon or epochs")
    groups=[{str(r["user_id"]) for r in rows} for rows in (train,val,test)]
    if any(groups[i]&groups[j] for i,j in [(0,1),(0,2),(1,2)]):
        raise ValueError("Learner overlap")
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    datasets=[KeyedTargets(rows,k,vocab) for rows in (train,val,test)]
    if any(len(d)==0 for d in datasets):
        raise ValueError("Empty target set")
    loaders=[DataLoader(d,batch_size=256 if i==0 else 512,shuffle=i==0,
                        collate_fn=keyed_collate,num_workers=0,
                        generator=torch.Generator().manual_seed(seed))
             for i,d in enumerate(datasets)]
    model=NeuralAdapter(architecture,vocab)
    opt=torch.optim.Adam(model.parameters(),lr=.002)
    criterion=nn.BCEWithLogitsLoss()
    def run(loader,training=False,collect=False):
        model.train(training)
        total=0.;n=0;records=[]
        for x,q,y,lengths,keys in loader:
            if training:opt.zero_grad()
            with torch.set_grad_enabled(training):
                logits=model(x,q,lengths)
                loss=criterion(logits,y)
                if not torch.isfinite(loss):
                    raise ValueError("Nonfinite loss")
                if training:
                    loss.backward();opt.step()
            total+=float(loss.detach())*len(y);n+=len(y)
            if collect:
                for key,label,p in zip(keys,y.tolist(),torch.sigmoid(logits).detach().tolist()):
                    records.append((*key,int(label),float(p)))
        return total/n,records
    best=float("inf");state=None;stale=0;history=[];best_epoch=None
    for epoch in range(1,epochs+1):
        tr,_=run(loaders[0],training=True)
        va,_=run(loaders[1])
        history.append({"epoch":epoch,"train_bce":tr,"validation_bce":va})
        if va<best-1e-5:
            best=va;state=copy.deepcopy(model.state_dict());best_epoch=epoch;stale=0
        else:
            stale+=1
            if stale>=3:break
    if state is None:raise ValueError("No valid checkpoint")
    model.load_state_dict(state)
    _,records=run(loaders[2],collect=True)
    predictions=validated(pd.DataFrame(records,columns=["learner","target_position","skill","y","p"]))
    return predictions,{"architecture":architecture,"seed":seed,"k":k,"best_epoch":best_epoch,"history":history,
                        "parameters":sum(p.numel() for p in model.parameters()),
                        "targets":list(map(len,datasets))}

def smoke():
    def rows(uid):
        return [{"user_id":uid,"skill_ids":["x","y","x"],"grades":[0,1,0]}]
    train,val,test=rows("train"),rows("val"),rows("test")
    vocab={"x":1,"y":2}
    a,_=fit_candidate(train,val,test,1,vocab,42,epochs=1)
    b,_=fit_candidate(train,val,test,1,vocab,42,epochs=1)
    if not a.equals(b):raise AssertionError("Seed repeatability failure")
    if a.target_position.tolist()!=[1,2] or a.y.tolist()!=[1,0]:
        raise AssertionError("Target key mismatch")
    for architecture in ("dkt","sakt","akt_inspired"):
        a,_=fit_candidate(train,val,test,1,vocab,42,epochs=1,architecture=architecture)
        b,_=fit_candidate(train,val,test,1,vocab,42,epochs=1,architecture=architecture)
        assert a.equals(b)
        assert a.target_position.tolist()==[1,2] and a.y.tolist()==[1,0]
    print("Common neural training smoke checks passed")

if __name__=="__main__":
    smoke()
