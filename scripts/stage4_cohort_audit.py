"""Reconstruct candidate Stage 4 cohort without training or evaluating models.
Aggregate output only. Does not certify absence of other historical cohort use.
"""
import argparse
import hashlib
import json
import random
from pathlib import Path
import pandas as pd
import numpy as np

SOURCE_SHA256 = "75e1f46131d5897a388c82411bc3032279899cb1f1e66a9043354d41234407a0"
SEED = 20261224

def require(condition, message):
    if not condition:
        raise ValueError(message)

def fingerprint(ids):
    return hashlib.sha256(json.dumps(sorted(ids), ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()

def partition(users):
    users = sorted(users)
    require(len(users) == len(set(users)) == 19840, "Unexpected eligible population")
    remaining = users
    previous = []
    for seed, size in [(20261022, 5000), (20261023, 5000), (20261026, 4000)]:
        chosen = set(random.Random(seed).sample(remaining, size))
        previous.append(chosen)
        remaining = [u for u in remaining if u not in chosen]
    require(len(remaining) == 5840, "Unexpected remainder")
    shuffled = remaining.copy()
    random.Random(SEED).shuffle(shuffled)
    splits = [set(shuffled[:4088]), set(shuffled[4088:4964]), set(shuffled[4964:])]
    groups = previous + splits
    require([len(g) for g in groups] == [5000,5000,4000,4088,876,876], "Wrong group sizes")
    require(sum(map(len, groups)) == len(set.union(*groups)) == len(users), "Cohort overlap or loss")
    return previous, splits

def audit(path):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == SOURCE_SHA256, "Source checksum mismatch")
    df = pd.read_csv(path, low_memory=False)
    df.columns = [str(c).strip().lower() for c in df.columns]
    cols = ["user_id","log_id","sequence_id","correct"]
    require(set(cols).issubset(df.columns) and df.columns.is_unique, "Invalid schema")
    require(len(df) == 708631, "Unexpected raw count")
    df = df[cols].copy()
    missing = df.isna().any(axis=1)
    for col in ["log_id","correct"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    invalid = missing | df.isna().any(axis=1) | ~df.correct.isin([0,1])
    require(int(invalid.sum()) == 24830, "Unexpected exclusion count")
    df = df.loc[~invalid].copy()
    require(np.isfinite(df.log_id).all() and (df.log_id == df.log_id.astype("int64")).all(), "Invalid log IDs")
    df["user_id"] = df.user_id.astype(str)
    require(not df.duplicated(["user_id","log_id"]).any(), "Duplicate learner-event key")
    previous, splits = partition(df.user_id.unique())
    return {"status":"candidate_cohort_reconstructed_pending_historical_audit",
            "source_sha256":SOURCE_SHA256,"eligible_learners":19840,
            "excluded_rows":24830,"previous_stage_sizes":list(map(len,previous)),
            "previous_stage_hashes":[fingerprint(g) for g in previous],
            "candidate_split_sizes":list(map(len,splits)),
            "candidate_split_hashes":[fingerprint(g) for g in splits],
            "overlap_with_reconstructed_stages":0,
            "historical_use_audit_complete":False,
            "holdout_evaluated":False}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--csv", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument("--smoke", action="store_true")
    a = p.parse_args()
    if a.smoke:
        users = [str(i) for i in range(19840)]
        first = partition(users)
        require(first == partition(list(reversed(users))), "Order-dependent sampling")
        try:
            partition(users[:-1])
        except ValueError:
            print("Synthetic partition checks passed")
            return
        raise RuntimeError("Invalid population accepted")
    if not a.csv or not a.output:
        p.error("--csv and --output required outside smoke mode")
    result = audit(a.csv)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
if __name__ == "__main__":
    main()
