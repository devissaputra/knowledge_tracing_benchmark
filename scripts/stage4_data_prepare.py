"""Data preparation library; no CLI and no model fitting."""
from pathlib import Path
import pandas as pd
from stage4_cohort_audit import audit,partition,fingerprint,require

def prepare(path):
    path=Path(path)
    evidence=audit(path)
    df=pd.read_csv(path,low_memory=False)
    df.columns=[str(c).strip().lower() for c in df.columns]
    df=df[["user_id","log_id","sequence_id","correct"]].copy()
    for c in ("log_id","correct"):
        df[c]=pd.to_numeric(df[c],errors="coerce")
    df=df.loc[df.notna().all(axis=1)&df.correct.isin([0,1])].copy()
    df["user_id"]=df.user_id.astype(str)
    df["sequence_id"]=df.sequence_id.astype(str)
    df["correct"]=df.correct.astype(int)
    _,splits=partition(df.user_id.unique())
    require([fingerprint(s) for s in splits]==evidence["candidate_split_hashes"],"Partition mismatch")
    groups=[]
    for ids in splits:
        sub=df[df.user_id.isin(ids)].sort_values(["user_id","log_id"],kind="stable")
        rows=[{"user_id":str(uid),"skill_ids":g.sequence_id.tolist(),"grades":g.correct.tolist()}
              for uid,g in sub.groupby("user_id",sort=True)]
        require({r["user_id"] for r in rows}==ids,"Learner mismatch")
        groups.append(rows)
    vocab=training_vocab(groups[0])
    return (*groups,vocab,evidence)

def training_vocab(train):
    skills=sorted({str(s) for r in train for s in r["skill_ids"]})
    require(bool(skills),"Empty training vocabulary")
    return {s:i+1 for i,s in enumerate(skills)}

def smoke():
    assert training_vocab([{"skill_ids":["z","a","z"]}])=={"a":1,"z":2}
    print("Training-only vocabulary check passed")

if __name__=="__main__":smoke()
