"""Synthetic-only runtime checks on a pinned source tree; no data paths accepted."""
import hashlib, json, os, subprocess, sys, platform
from pathlib import Path
import torch
HERE=Path(__file__).resolve().parent
ROOT=Path(sys.argv[1]).resolve()
status={"mode":"synthetic-only","real_data_evaluated":False,"torch":torch.__version__,"python":platform.python_version(),"checks":{}}
hashes=json.loads((HERE/"frozen_source_hashes.json").read_text())
for name,digest in hashes.items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest, name
status["checks"]["frozen_source_hashes"]="pass"
env=dict(os.environ,PYTHONPATH=os.pathsep.join(map(str,[HERE,ROOT/"src",ROOT/"scripts"])),HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",PYTHONHASHSEED="0",CUDA_VISIBLE_DEVICES="")
commands=[
 ("cohort_fixture",[ROOT/"scripts/stage4_cohort_audit.py","--smoke"]),
 ("vocabulary_fixture",[ROOT/"scripts/stage4_data_prepare.py"]),
 ("key_alignment",[ROOT/"scripts/stage4_evaluation_checks.py"]),
 ("metrics",[ROOT/"scripts/stage4_metrics.py"]),
 ("static_priors",[ROOT/"scripts/stage4_priors.py"]),
 ("window_bkt",[ROOT/"scripts/stage4_bkt.py"]),
 ("original_stage3_smoke",[ROOT/"scripts/matched_history_budget_2026.py","--smoke"]),
 ("keyed_stage3_gru_fixture",[HERE/"keyed_gru_fixture.py"]),
 ("neural_adapter",[ROOT/"scripts/stage4_neural_adapter.py"]),
 ("neural_repeatability",[ROOT/"scripts/stage4_neural_train.py"]),
 ("neural_prefix_audit",[ROOT/"scripts/stage4_prefix_audit.py"]),
 ("all_125_synthetic_configs",[ROOT/"scripts/stage4_all_models.py"]),
 ("stage4_core_pipeline",[ROOT/"scripts/stage4_core_pipeline.py"]),
]
ok=True
for name,args in commands:
    p=subprocess.run([sys.executable,*map(str,args)],env=env,cwd=ROOT,capture_output=True,text=True)
    status["checks"][name]={"status":"pass" if p.returncode==0 else "fail","returncode":p.returncode}
    print(f"CHECK {name}: {status['checks'][name]['status']}",flush=True)
    print(p.stdout+p.stderr,flush=True)
    ok &= p.returncode==0
status["runtime_status"]="passed" if ok else "failed"
Path("synthetic-verification-status.json").write_text(json.dumps(status,indent=2,allow_nan=False)+"\n")
print("FINAL_SYNTHETIC_STATUS",json.dumps(status),flush=True)
sys.exit(0 if ok else 1)
