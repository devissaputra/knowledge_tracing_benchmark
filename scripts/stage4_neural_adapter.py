"""Adapters for common keyed prefix batches; synthetic development only."""
import torch
from torch import nn
from matched_history_budget_2026 import WindowGRU
from stage4_dkt import WindowDKT
from stage4_sakt import WindowSAKT
from stage4_akt import WindowAKT

class NeuralAdapter(nn.Module):
    def __init__(self,name,vocab):
        super().__init__()
        if sorted(vocab.values())!=list(range(1,len(vocab)+1)):
            raise ValueError("Vocabulary must reserve zero for unknown skills")
        n=len(vocab)+1
        self.name=name
        constructors={"gru":lambda:WindowGRU(n-1),"dkt":lambda:WindowDKT(n),
                      "sakt":lambda:WindowSAKT(n),"akt_inspired":lambda:WindowAKT(n)}
        if name not in constructors:raise ValueError("Unknown model")
        self.model=constructors[name]()
    def forward(self,x,q,lengths):
        if self.name=="gru":return self.model(x,q,lengths)
        return self.model(x,lengths,q)

def smoke():
    vocab={"x":1,"y":2}
    x=torch.tensor([[5,0],[1,6]])
    q=torch.tensor([0,2]);lengths=torch.tensor([1,2])
    for name in ("gru","dkt","sakt","akt_inspired"):
        m=NeuralAdapter(name,vocab)
        logits=m(x,q,lengths)
        assert logits.shape==(2,) and torch.isfinite(logits).all()
        nn.functional.binary_cross_entropy_with_logits(logits,torch.tensor([0.,1.])).backward()
    print("Common neural interface checks passed")
if __name__=="__main__":smoke()
