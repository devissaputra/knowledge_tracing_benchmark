"""DKT-style LSTM architecture with target-skill output selection."""
import torch
from torch import nn
from torch.nn.utils.rnn import pack_padded_sequence

class WindowDKT(nn.Module):
    def __init__(self,n_skills,hidden=48,embedding=24):
        super().__init__()
        self.n_skills=n_skills
        self.embedding=nn.Embedding(2*n_skills+1,embedding,padding_idx=0)
        self.lstm=nn.LSTM(embedding,hidden,batch_first=True)
        self.output=nn.Linear(hidden,n_skills)

    def forward(self,tokens,lengths,target_skill):
        if tokens.ndim!=2 or lengths.ndim!=1 or target_skill.ndim!=1:
            raise ValueError("Invalid tensor dimensions")
        if len(tokens)!=len(lengths) or len(tokens)!=len(target_skill):
            raise ValueError("Batch mismatch")
        if torch.any(lengths<1) or torch.any(lengths>tokens.shape[1]):
            raise ValueError("Invalid prefix length")
        if torch.any(target_skill<0) or torch.any(target_skill>=self.n_skills):
            raise ValueError("Invalid target skill")
        packed=pack_padded_sequence(self.embedding(tokens),lengths.cpu(),batch_first=True,enforce_sorted=False)
        _,(hidden,_)=self.lstm(packed)
        return self.output(hidden[-1]).gather(1,target_skill[:,None]).squeeze(1)

def smoke():
    torch.manual_seed(42)
    m=WindowDKT(4).eval()
    x=torch.tensor([[1,4,0],[2,3,5]])
    lengths=torch.tensor([2,3]);skill=torch.tensor([1,2])
    a=m(x,lengths,skill)
    assert a.shape==(2,) and torch.isfinite(a).all()
    changed=x.clone();changed[0,2]=8
    assert torch.allclose(a,m(changed,lengths,skill))
    assert torch.allclose(a[:1],m(x[:1,:2],lengths[:1],skill[:1]),atol=1e-6)
    loss=nn.functional.binary_cross_entropy_with_logits(a,torch.tensor([1.,0.]))
    loss.backward()
    assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in m.parameters())
    print("DKT architecture smoke tests passed")

if __name__=="__main__":smoke()
