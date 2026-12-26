# Reproducing the ASSISTments 2009 and 2015 analysis

[Public preprint](https://arxiv.org/abs/2611.32489) · [Archived result fields and checksums](docs/evidence-2026-12-18.md) · [Verification history](docs/2026_manuscript_evidence_reconciliation.md)

## Check stored values

Run this read-only check from the repository root using standard Python 3 with assertions enabled. It reads the archived results without downloading learner records or training models.

```sh
python scripts/verify_2026_manuscript_evidence.py
```

## Recompute from source data

Use a separate working copy because the analysis writes generated files. The following commands assume Python 3.11, access to the public data sources and a POSIX shell. Direct package versions are listed in [requirements-repro.txt](requirements-repro.txt). Platform libraries and transitive dependencies can vary.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-repro.txt
python -m pip install 'gdown>=5.2,<6'
PYTHONPATH=src python scripts/audit_corrected_2009.py
PYTHONPATH=src python scripts/matched_history_budget_2026.py
python scripts/verify_2026_manuscript_evidence.py
```

Compare the source fingerprints, cohort sizes, definitions and reported precision with the [pinned evidence](docs/evidence-2026-12-18.md). A byte-level difference in generated JSON can reflect execution metadata. Investigate numerical differences before changing the reference files. Keep learner-level data outside version control.

## Earlier ASSISTments 2009 benchmark

### Environment

The repository keeps two dependency files for different purposes:

- `requirements.txt` provides bounded top-level ranges for normal development and CI;
- `requirements-repro.txt` pins the exact top-level versions used by the successful empirical GitHub Actions environment recorded on 2026-09-25.

For a reproduction run, use Python 3.11:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-repro.txt
pip install pytest==9.1.1
```

For ordinary development against compatible newer patch/minor releases, use `requirements.txt`.

### Frozen run

```bash
PYTHONPATH=src pytest -q
PYTHONPATH=src python src/run_experiment.py
```

The runner downloads the pinned ASSISTments mirror revision, records the parquet SHA-256, verifies one unique learner row per `user_id`, applies the learner-disjoint split, tunes BKT on validation learners only, fits PFA and GRU models using training data, and evaluates only on final test learners.

### Frozen comparisons

The study reports:

1. global correctness prior;
2. skill prior with global fallback;
3. fixed-parameter BKT;
4. validation-tuned BKT;
5. PFA-style logistic regression;
6. compact GRU knowledge tracer.

The full GRU experiment uses seeds 13, 42, and 73. Individual runs remain in `results/metrics.json`, and the generated summary reports repeated-seed stability. Brier-score uncertainty is resampled by learner so within-learner interactions remain together.

### Generated evidence

A successful full run writes:

- `results/metrics.json`;
- `results/summary.md`;
- `results/figures/calibration.png`;
- `paper/results.md`.

These files are generated from the same runner. Numerical claims in the manuscript should be taken from those artifacts rather than copied independently.

### Reproduction boundary

The dataset bytes are pinned by upstream Git revision and recorded SHA-256. Exact floating-point results can still vary with operating system, CPU/GPU implementation, BLAS libraries, and transitive dependencies. The generated metrics therefore record key runtime package versions, and `requirements-repro.txt` records the successful top-level package set.

The exact historical GitHub Actions environment remains the strongest reproduction reference because a Python lock file cannot fully freeze system libraries or hardware behavior.

## Environment replay audit (26 December 2026)

[Successful GitHub Actions run](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/51915170609) at revision `10fa93bd5be43c7fb2ac9fd6acc980eebfb2daa4` resolved dependencies in a fresh Python 3.11 environment, replayed the resolved package list in a second environment, checked package consistency, ran tests and checked archived numerical evidence. [Audit artifact](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/51915170609/artifacts/17899216666) contains the resolved package list and runtime metadata; GitHub reports expiry on 26 March 2027. Download and retain it for longer-term reuse. This is a platform-specific package-version snapshot, not a hash-locked cross-platform environment or a fresh raw-data experiment.

## Fresh raw-data reproduction (26 December 2026)

[Read-only reproduction run 51918554536](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/51918554536) completed successfully at revision `136256c73b73e17e09ca53801ae916c5d02c3bff`. The workflow reran the corrected 2009 source audit and 2015 matched-history experiment and passed the archived-evidence verifier before and after recomputation. Aggregate outputs were uploaded separately without overwriting canonical results. This is automated reproduction, not independent third-party validation or exhaustive manuscript reconciliation.
