"""SAKT-style target-query attention over a bounded observed prefix."""
import torch
from torch import nn

class WindowSAKT(nn.Module):
    def __init__(self,n_skills,hidden=48,heads=4,max_history=50):
        super().__init__()
        self.interaction=nn.Embedding(2*n_skills+1,hidden,padding_idx=0)
        self.skill=nn.Embedding(n_skills,hidden)
        self.position=nn.Embedding(max_history,hidden)
        self.attention=nn.MultiheadAttention(hidden,heads,batch_first=True)
        self.norm=nn.LayerNorm(hidden)
        self.ff=nn.Sequential(nn.Linear(hidden,hidden*2),nn.ReLU(),nn.Linear(hidden*2,hidden))
        self.norm2=nn.LayerNorm(hidden)
        self.output=nn.Linear(hidden,1)

    def forward(self,tokens,lengths,target_skill):
        if tokens.ndim!=2 or torch.any(lengths<1) or torch.any(lengths>tokens.shape[1]):
            raise ValueError("Invalid prefix")
        positions=torch.arange(tokens.shape[1],device=tokens.device)
        mask=positions[None,:]>=lengths[:,None]
        safe=tokens.masked_fill(mask,0)
        memory=self.interaction(safe)+self.position(positions)[None,:,:]
        q=self.skill(target_skill)[:,None,:]
        attended,_=self.attention(q,memory,memory,key_padding_mask=mask,need_weights=False)
        h=self.norm(q+attended)
        h=self.norm2(h+self.ff(h))
        return self.output(h).reshape(-1)

def smoke():
    torch.manual_seed(42)
    m=WindowSAKT(4).eval()
    x=torch.tensor([[1,4,0],[2,3,5]])
    lengths=torch.tensor([2,3]);skills=torch.tensor([1,2])
    a=m(x,lengths,skills)
    assert a.shape==(2,) and torch.isfinite(a).all()
    altered=x.clone();altered[0,2]=8
    assert torch.allclose(a,m(altered,lengths,skills),atol=1e-6)
    assert torch.allclose(a[:1],m(x[:1,:2],lengths[:1],skills[:1]),atol=1e-6)
    nn.functional.binary_cross_entropy_with_logits(a,torch.tensor([1.,0.])).backward()
    assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in m.parameters())
    print("SAKT architecture smoke tests passed")

if __name__=="__main__":smoke()
