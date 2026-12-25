# Reproducibility evidence archive

This directory preserves aggregate evidence for the historical benchmarks and the bounded-history extension. It contains no raw learner records or individual predictions.

- `metrics.json`: historical 2009 mirror model metrics.
- `official_2009_mirror_parity_audit.json`: corrected-source parity audit.
- `corrected_2009_sensitivity.json`: corrected-source exploratory predictor comparison.
- `confirmatory_assist2015_stage2.json`: second-stage aggregate outcome.
- `stage3_aggregate.json`: complete frozen Stage 3 aggregate (SHA-256 72ce4de69910a0daf51d1c816a95744929b0ada333f3d9c3b3be1d1909456e72).
- `figure-evidence.zip.b64`: losslessly encoded ZIP containing aggregate historical test metrics, robustness metrics, complete Stage 3 aggregate, Stage 4 aggregate metrics, targeted primary-contrast reproduction, figure generator, reference CSV, pinned figure dependencies and separate research dependency lock. Decode with `base64 -d figure-evidence.zip.b64 > figure-evidence.zip`, verify SHA-256 53b1c619d11d08b20f7efd2141ed67279c2164cda926bbf9f23edb9d331ea00e, then unzip.
- `environment-lock.txt`: installed dependency lock from successful clean research-environment workflow run 51776557822. It is not proof that the original historical environment was identical.

## Reproduce figures

In a new Python 3.13 virtual environment, install the extracted `requirements-figures.txt`, run `python -I regenerate_figures.py`, and compare `SI04_figures/plotted_values.csv` with the reference `plotted_values.csv` using `cmp`. Expected reference SHA-256: 5d32c1cf3ca459e258981469297d3a972babe724857735071a550d63485e1d37.

Clean figure reproduction run 51865829370 passed all steps, including fresh installation, pip check, five decoded PNGs and exact CSV equality across 73 plotted values. Artifact 17880205644 (archive digest f047818160b9af6f7f87b7dfefd0cd25c6c67f8f637a2630e936e5302c5e4ea5) holds regenerated outputs; the repository archive avoids reliance on temporary artifact retention.

Stage 4 full execution: run 51524266236 (commit 4ac4696c109554c3666b02295c2ac6909a560132). Targeted primary contrast: run 51586760676 (commit cce095c12b585ecc9f48789d74ceb66fa51d8084). The latter refits the ordered logistic model and five GRU seeds at K=20, not all 125 configurations. No assertion of independent full-grid retraining or independent verification of every historical model is made.

Original dataset records must be obtained from the official provider under applicable terms. Do not redistribute student-level records.
