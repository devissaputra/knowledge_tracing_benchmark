"""Synthetic-only keyed GRU test. No empirical entry point or data download."""
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader
from matched_history_budget_2026 import HistoryTargets, WindowGRU, collate, frame, predictions, align

class KeyedEvaluationTargets(HistoryTargets):
    def __getitem__(self,i):
        x,q,y=super().__getitem__(i)
        ri,t=self.index[i]
        _,_,uid,skills=self.data[ri]
        return x,q,y,(str(uid),int(t),str(skills[t]),int(y))

def collate_keyed(batch):
    return (*collate([item[:3] for item in batch]),[item[3] for item in batch])

def fit_gru(train,val,test,k,vocab,epochs=12):
    torch.manual_seed(42);np.random.seed(42);torch.set_num_threads(2)
    td=HistoryTargets(train,k,vocab)
    vd=HistoryTargets(val,k,vocab)
    ed=KeyedEvaluationTargets(test,k,vocab)
    gen=torch.Generator().manual_seed(42)
    tl=DataLoader(td,batch_size=256,shuffle=True,collate_fn=collate,generator=gen,num_workers=0)
    vl=DataLoader(vd,batch_size=512,shuffle=False,collate_fn=collate,num_workers=0)
    el=DataLoader(ed,batch_size=512,shuffle=False,collate_fn=collate_keyed,num_workers=0)
    m=WindowGRU(len(vocab));opt=torch.optim.Adam(m.parameters(),lr=0.002)
    criterion=nn.BCEWithLogitsLoss()
    best=float("inf");best_epoch=0;best_weights=None;stale=0;history=[]
    def evaluate(loader,trainmode):
        m.train(trainmode);loss_sum=0;num=0
        ps=[]; observed_keys=[]
        for batch in loader:
            x,q,y,lengths=batch[:4]
            if len(batch)==5:
                keys=batch[4]
                if trainmode or any(key[3]!=int(label) for key,label in zip(keys,y.tolist())):
                    raise RuntimeError("Keyed batch label mismatch")
                observed_keys.extend(keys)
            if trainmode:opt.zero_grad()
            with torch.set_grad_enabled(trainmode):
                logits=m(x,q,lengths);loss=criterion(logits,y)
                if trainmode:loss.backward();opt.step()
            loss_sum+=float(loss.detach())*len(y);num+=len(y)
            if not trainmode:ps.extend(torch.sigmoid(logits).detach().numpy().tolist())
        return loss_sum/max(num,1),ps,observed_keys
    for epoch in range(1,epochs+1):
        tr,_,_=evaluate(tl,True)
        with torch.no_grad():v,_,_=evaluate(vl,False)
        history.append({"epoch":epoch,"train_bce":tr,"validation_bce":v})
        if v<best-1e-5:
            best=v;best_epoch=epoch;stale=0;best_weights={name:x.detach().clone() for name,x in m.state_dict().items()}
        else:
            stale+=1
            if stale>=3:break
    m.load_state_dict(best_weights)
    with torch.no_grad():_,prob,keys=evaluate(el,False)
    ff=frame(test,k)
    if len(keys)!=len(prob) or len(keys)!=len(ff[1]):
        raise RuntimeError("GRU target count mismatch")
    out=pd.DataFrame([(*key,p) for key,p in zip(keys,prob)],columns=["learner","target_position","skill","y","p"])
    if out.duplicated(["learner","target_position"]).any():
        raise RuntimeError("Duplicate neural target key")
    expected=predictions(ff[1],np.zeros(len(ff[1])),ff[2],ff[3],ff[4])
    align(expected,out)
    return out,{"best_epoch":best_epoch,"epochs_completed":len(history),
                "history":history, "train_targets":len(td),"validation_targets":len(vd),
                "test_targets":len(ed)}
def main():
    def rows(prefix, unseen=False):
        return [dict(user_id=f"{prefix}{i}", skill_ids=["x","y","z" if unseen else "x","z" if unseen else "x"], grades=[i%2,1,0,1]) for i in range(4)]
    a,b,c=rows("train"),rows("validation"),rows("test",True)
    p=[]
    for k in (1,20):
        r,d=fit_gru(a,b,c,k,{"x":1,"y":2},epochs=1)
        assert len(r)==12 and np.isfinite(r.p).all() and r.p.between(0,1).all()
        assert r.target_position.tolist()==[1,2,3]*4
        assert r.skill.tolist()==["y","z","z"]*4
        assert d["best_epoch"]==1 and d["test_targets"]==12
        repeat,_=fit_gru(a,b,c,k,{"x":1,"y":2},epochs=1)
        assert r.equals(repeat)
        p.append(r)
    align(*p)
    # Negative test: permuted keyed prediction rows must not align positionally.
    try:
        align(p[0],p[1].iloc[::-1])
    except ValueError:
        pass
    else:
        raise AssertionError("Permuted predictions accepted")
    print("SYNTHETIC KEYED GRU VERIFIED: 2 windows, repeated seeds, unknown skill, exact keys, negative test")

if __name__=="__main__":
    main()
