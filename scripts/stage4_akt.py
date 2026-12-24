"""AKT-inspired bounded-prefix baseline, not canonical AKT."""
import math
import torch
from torch import nn

class WindowAKT(nn.Module):
    def __init__(self,n_skills,hidden=48,heads=4):
        super().__init__()
        if hidden%heads:raise ValueError("Invalid head dimension")
        self.heads=heads;self.d=hidden//heads
        self.interaction=nn.Embedding(2*n_skills+1,hidden,padding_idx=0)
        self.skill=nn.Embedding(n_skills,hidden)
        self.q=nn.Linear(hidden,hidden);self.k=nn.Linear(hidden,hidden);self.v=nn.Linear(hidden,hidden)
        self.decay=nn.Parameter(torch.zeros(heads))
        self.norm=nn.LayerNorm(hidden)
        self.output=nn.Sequential(nn.Linear(hidden,hidden),nn.ReLU(),nn.Linear(hidden,1))
    def forward(self,tokens,lengths,target_skill):
        b,t=tokens.shape
        if torch.any(lengths<1) or torch.any(lengths>t):raise ValueError("Invalid prefix")
        pos=torch.arange(t,device=tokens.device)
        mask=pos[None,:]>=lengths[:,None]
        memory=self.interaction(tokens.masked_fill(mask,0))
        query=self.skill(target_skill)
        q=self.q(query).reshape(b,self.heads,self.d)
        k=self.k(memory).reshape(b,t,self.heads,self.d).transpose(1,2)
        v=self.v(memory).reshape(b,t,self.heads,self.d).transpose(1,2)
        distance=(lengths[:,None]-1-pos[None,:]).clamp_min(0)
        scores=(q[:,:,None,:]*k).sum(-1)/math.sqrt(self.d)
        scores=scores-nn.functional.softplus(self.decay)[None,:,None]*distance[:,None,:]
        weights=scores.masked_fill(mask[:,None,:],float("-inf")).softmax(-1)
        context=(weights[:,:,:,None]*v).sum(2).reshape(b,-1)
        return self.output(self.norm(query+context)).squeeze(-1)

def smoke():
    torch.manual_seed(42)
    m=WindowAKT(4).eval()
    x=torch.tensor([[1,4,0],[2,3,5]])
    lengths=torch.tensor([2,3]);skills=torch.tensor([1,2])
    a=m(x,lengths,skills)
    assert a.shape==(2,) and torch.isfinite(a).all()
    changed=x.clone();changed[0,2]=8
    assert torch.allclose(a,m(changed,lengths,skills),atol=1e-6)
    assert torch.allclose(a[:1],m(x[:1,:2],lengths[:1],skills[:1]),atol=1e-6)
    nn.functional.binary_cross_entropy_with_logits(a,torch.tensor([1.,0.])).backward()
    assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in m.parameters())
    print("AKT-inspired architecture smoke tests passed")

if __name__=="__main__":smoke()
