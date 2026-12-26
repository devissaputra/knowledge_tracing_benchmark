# When Knowledge-Tracing Rankings Depend on Available History

**[Read the preprint](https://arxiv.org/abs/2611.32489)** · [Check the reported numbers](docs/evidence-2026-12-18.md) · [Reproduction instructions](REPRODUCIBILITY.md) · [Manuscript versions](docs/2026_manuscript_evidence_reconciliation.md)

Devis Wawan Saputra (2026). *[When Knowledge-Tracing Rankings Depend on Available History: A Source-Correction and Matched-Information Audit on ASSISTments 2009 and 2015](https://arxiv.org/abs/2611.32489)*. arXiv:2611.32489. Preprint. This manuscript has not been peer reviewed.

## Quick technical review

| Review task | Entry point |
| --- | --- |
| Inspect research architecture and traceability | [Research pipeline](docs/research_pipeline.md) |
| Understand the data and provenance | [DATA.md](DATA.md) |
| Inspect the reported values and checksums | [Archived evidence](docs/evidence-2026-12-18.md) |
| Recompute or check stored results | [REPRODUCIBILITY.md](REPRODUCIBILITY.md) |
| Inspect automated tests | [tests/](tests/) |
| Cite the software | [CITATION.cff](CITATION.cff) |
| Review software reuse terms | [MIT license](LICENSE) |

The reproduction requirements pin direct dependencies, not the complete transitive or system environment. Cite the exact Git revision used. The software license does not replace upstream dataset access and reuse terms.

## What changes when models see more history?

I compared three predictors on the same 20,592 ASSISTments 2015 responses from 582 test learners. I limited the available history to one or up to twenty prior events. At twenty events the GRU overtook the count-based model. The order-aware logistic model still had the lowest Brier score. The choice of baseline changes the interpretation.

| Model | One event | Up to twenty |
| --- | ---: | ---: |
| Count-based logistic | 0.177882 | 0.176674 |
| Order-aware logistic | 0.177882 | 0.173885 |
| GRU | 0.180003 | 0.175140 |

Lower Brier scores indicate lower mean squared probability error. At twenty events the GRU score exceeded the order-aware score by 0.001255. The exploratory learner-level bootstrap 95% interval was 0.000075 to 0.002426. The models encode history differently, so the result cannot isolate an architectural effect.

In a separate [2009 data audit](results/official_2009_mirror_parity_audit.json), 817 of 4,148 shared learners had different ordered skill-response sequences across the corrected release and a processed mirror. The two datasets serve different analyses.

- **2015 comparison** · [Protocol](METHODOLOGICAL_2026_PROTOCOL.md) · [Experiment](scripts/matched_history_budget_2026.py) · [Results](results/matched_history_budget_2026.json) · [Detailed tables](paper/METHODOLOGICAL_2026_EXECUTED_RESULTS.md)
- **2009 audit** · [Audit script](scripts/audit_corrected_2009.py) · [Source comparison](results/official_2009_mirror_parity_audit.json)
- **Draft history** · [Earlier LaTeX draft](paper/main_methodological_2026.tex) · [Figure script](paper/generate_figures.py) · [Historical QA](paper/METHODOLOGICAL_2026_FINAL_QA.json). The October source has not been reconciled line by line with the public preprint.

## What the workflow verified

| Run (UTC) | Outcome and scope |
| --- | --- |
| [26 October 2026 · 40310733288](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/40310733288) | **Failed.** Calculations, numerical checks and aggregate upload succeeded. The final archive push failed because the branch had advanced. |
| [7 November 2026 · 42346221874](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/42346221874) | **Passed.** Execution, validation and artifact upload on the research branch at `d12d2e3`. |
| [7 November 2026 · 42347235331](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/42347235331) | **Passed.** The same stages on the research branch at `daea85e`. |

The November runs used `research/kt-methodological-2026-history-budget` and did not repeat the archive push. The [workflow](.github/workflows/matched-history-budget-2026.yml) retains aggregate evidence as an artifact. A passing job alone cannot establish that an artifact matches every figure or table in the paper.

Run this read-only check from the repository root using standard Python 3 with assertions enabled. It reads the archived results without downloading learner records or training models.

```sh
python scripts/verify_2026_manuscript_evidence.py
```

---

## Earlier ASSISTments 2009 benchmark (preserved)

This study asks how much predictive value different forms of learner history add when the evaluation is kept genuinely learner-disjoint. It uses 4,148 ASSISTments 2009 learners and 274,331 interactions, splitting learners rather than individual attempts into 70% training, 15% validation, and 15% final test partitions. Under one frozen protocol, it compares a global prior, a skill prior, fixed and validation-tuned Bayesian Knowledge Tracing, a PFA-style logistic model based on prior learner-skill successes and failures, and a compact GRU sequence model. Every stateful prediction is generated before the response being predicted is observed, preventing the current answer from leaking into the model state.

On 623 held-out learners, the seed-42 GRU achieves ROC-AUC 0.7470 and Brier score 0.1800, compared with 0.6982 and 0.1976 for PFA. The three GRU seeds average ROC-AUC 0.7471 with sample SD 0.0008. These results support better response prediction under this historical benchmark; they do not establish instructional benefit or justify high-stakes interpretations of a learner’s knowledge.

## Start here

- [Calculations, evidence and verification scope](CALCULATIONS.md)
- [Figure sources and exact numerical paths](docs/figure_spec.json)
- [Working paper](paper/paper.md)
- [Data and provenance](DATA.md)

![Study question, data, design and interpretation](assets/review_overview.svg)

![Defined calculation and source-linked evidence](assets/review_calculations.svg)

**Scope of the earlier benchmark review:** That review inspected stored empirical results without independently rerunning the complete original experiment. The subsequent 2026 source-correction and matched-history evidence is documented separately above.

## Detailed project documentation

[![CI](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/workflows/ci.yml/badge.svg)](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/workflows/ci.yml)
[![Empirical Study](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/workflows/empirical.yml/badge.svg)](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/workflows/empirical.yml)

**Research Bundle · AI in Education · learner modeling · empirical knowledge tracing**

A reproducible, learner-disjoint comparison of transparent and recurrent next-response models on real ASSISTments 2009 sequences. The benchmark compares simple priors, fixed and validation-tuned Bayesian Knowledge Tracing, a PFA-style logistic model, and a compact GRU knowledge tracer under one controlled protocol.

This repository is designed to make the evidence chain inspectable: source provenance, leakage safeguards, model-selection boundaries, test metrics, uncertainty, error analysis, ethics, and generated research artifacts are all kept in the repository.


## Research questions

1. Do stateful learner models improve held-out next-response probability quality over global and skill priors?
2. Does validation-tuned BKT improve over a fixed parameterization?
3. Does a PFA-style model using only prior learner-skill successes and failures improve probability quality?
4. Does a compact GRU knowledge tracer add useful sequence information beyond transparent baselines?
5. Do conclusions differ between a learner's first encounter with a skill key and repeated encounters?
6. Are Brier-score differences robust when uncertainty is resampled at the learner level?
7. How stable is the recurrent result across prespecified random seeds?

## Real dataset and provenance

The executable adapter retrieves the public `Atomi/ASSISTments2009` sequence representation pinned to revision:

`c72a664a9693547fb206652ed2ce18e62d320c7d`

The runner records the exact parquet SHA-256, learner count, unique learner count, and interaction count. The mirror is a retrieval representation; the original ASSISTments collection remains the scientific data source. See [DATA.md](DATA.md) and [docs/dataset_card.md](docs/dataset_card.md).

Raw learner data are not committed to the repository.

## Leakage safeguards and split protocol

Before partitioning, the runner requires exactly one serialized row per `user_id`. Duplicate learner rows raise an error.

After that validation:

- 70% of learners are assigned to training;
- 15% to validation;
- 15% to the final test set;
- the split seed is 42;
- no learner crosses partitions;
- every stateful probability is emitted before the response being predicted is observed.

Training learners fit priors, PFA, GRU parameters, and the GRU skill vocabulary. Validation learners are used for BKT parameter selection and GRU early stopping. Final test learners are reserved for evaluation.

## Compared models

1. **Global prior** — training correctness rate.
2. **Skill prior** — training skill rate with global fallback.
3. **Fixed BKT** — explicit fixed Bayesian Knowledge Tracing parameters.
4. **Validation-tuned BKT** — parameters selected from the frozen validation grid.
5. **PFA-style logistic model** — skill identity plus prior learner-skill successes and failures.
6. **Compact GRU knowledge tracer** — recurrent sequence model with documented prior fallback.

The GRU is a compact recurrent benchmark, not a claim of reproducing every canonical Deep Knowledge Tracing implementation. The full empirical run uses seeds **13, 42, and 73** and records both individual runs and repeated-seed summary statistics.

Modern attention-based KT models are discussed in [docs/related_work.md](docs/related_work.md) as extensions; they are not claimed as implemented models.

## Evaluation

The final learner-disjoint test set reports:

- ROC-AUC;
- average precision;
- Brier score;
- log loss;
- ECE-10;
- first-seen skill for learner versus repeated-skill slices;
- learner-block bootstrap Brier differences against the skill-prior baseline;
- repeated-seed GRU stability;
- high-error skill diagnostics with minimum support.

**Terminology:** `first_seen_skill_for_learner` means the first occurrence of the observed skill key in that learner's sequence. It does not mean the skill is globally unseen in training.

The machine-readable source of truth is [results/metrics.json](results/metrics.json). The human-readable table in [results/summary.md](results/summary.md), manuscript results in [paper/results.md](paper/results.md), and measured calibration figure are generated by the same runner.


## Reproduce

For the closest reproduction of the successful empirical GitHub Actions environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-repro.txt
pip install pytest==9.1.1
PYTHONPATH=src python -m pytest -q
PYTHONPATH=src python src/run_experiment.py
```

For normal development against bounded compatible package versions, use `requirements.txt`.

See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) for the environment boundary and reproducibility notes.

## Research-bundle evidence map

| Evidence | Location |
|---|---|
| Research questions and protocol | [docs/research_protocol.md](docs/research_protocol.md) |
| Dataset provenance and split unit | [DATA.md](DATA.md) |
| Dataset card | [docs/dataset_card.md](docs/dataset_card.md) |
| Model / benchmark card | [reports/model_card.md](reports/model_card.md) |
| Related work and benchmark positioning | [docs/related_work.md](docs/related_work.md) |
| Executable experiment | [src/run_experiment.py](src/run_experiment.py) |
| Core BKT implementation | [src/knowledge_tracing_benchmark/core.py](src/knowledge_tracing_benchmark/core.py) |
| Automated tests | [tests/](tests/) |
| Machine-readable results | [results/metrics.json](results/metrics.json) |
| Generated result summary | [results/summary.md](results/summary.md) |
| Manuscript draft | [paper/paper.md](paper/paper.md) |
| Ethics and non-claims | [ETHICS.md](ETHICS.md) |
| Evidence contract | [RESEARCH_BUNDLE.md](RESEARCH_BUNDLE.md) |

## Interpretation boundary

Knowledge-tracing probabilities are model-dependent predictive summaries. They are not direct measurements of intelligence, motivation, effort, disability, potential, or stable mastery.

Better held-out prediction does not by itself demonstrate better teaching, causal learning improvement, fairness, or suitability for automated educational decisions.

This repository therefore presents a controlled empirical benchmark, not a deployment claim and not a state-of-the-art leaderboard claim.

## Review path for the earlier benchmark

For a fast technical review:

**README → DATA → research protocol → experiment runner → tests → generated results → model card → ethics → manuscript**

The central question for review is not whether one model has the highest single score, but whether the comparison is reproducible, leakage-resistant, appropriately scoped, and supported by inspectable evidence.
