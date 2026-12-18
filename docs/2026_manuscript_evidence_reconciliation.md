# Public preprint and verification record

**Updated 18 December 2026.** Cite the [public preprint](https://arxiv.org/abs/2611.32489). The fingerprint below identifies the November review copy only. The [dated evidence guide](evidence-2026-12-18.md) identifies the result files and the checks performed. Exact source-to-preprint correspondence remains unverified.

## Review copy fingerprint

- Supplied manuscript edition: **6 November 2026**, 10 pages.
- PDF SHA-256: `837c561dd986989095e8fb5abe91fcdd595540a8cf8683b01d947bcc849f614d`.
- This fingerprint identifies the uploaded reviewer-facing PDF, which is **not stored as an exact binary file in this repository**. It does not certify a matching LaTeX source or arXiv ZIP.

## Manuscript and GitHub evidence reconciliation (7 November 2026)

This is an audit note, not external peer review or a claim of completed end-to-end independent reproduction.

### Manuscript and canonical evidence

The 6 November 2026 PDF, *When Knowledge-Tracing Rankings Depend on Available History: A Source-Correction and Matched-Information Audit on ASSISTments 2009–2015*, was the author’s supplied review copy. Its independent checks cite [run 40724144930](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/40724144930) for the 2015 matched-history computation, [run 40724726591](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/40724726591) for the corrected 2009 source audit, and [run 40731376499](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/40731376499) for corrected-2009 model estimates. GitHub reports completed-successful jobs in all three. Those earlier independent checks strengthen computational provenance, although this review did not itself rerun data and models. The repository contains the earlier LaTeX manuscript at `paper/main_methodological_2026.tex`. The 6 November PDF has not been established as byte-identical or line-by-line synchronized with that LaTeX version. Do not identify the earlier LaTeX file as the exact source of that later PDF without completing reconciliation.

Canonical executed stage-3 evidence is in:
- `METHODOLOGICAL_2026_PROTOCOL.md`
- `scripts/matched_history_budget_2026.py`
- `results/matched_history_budget_2026.json`
- `paper/METHODOLOGICAL_2026_EXECUTED_RESULTS.md`

At K=20, the recorded Brier scores are 0.176674 (count), 0.173885 (order-aware logistic), and 0.175140 (GRU), on 20,592 common target responses from 582 evaluable test learners. The learner-cluster bootstrap interval for GRU minus order-aware logistic is [0.000075, 0.002426]. The reported stage-3 numbers agree with the 6 November PDF at display precision. This check does **not** establish that every other table, figure, reference or supplement in the PDF is synchronized.

## The 26 October 2026 archive failure

[Workflow run 40310733288](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/40310733288) finished smoke checks, downloaded the declared 2015 source, computed both history budgets, passed numerical assertions and uploaded an aggregate artifact. Its overall status was **failure** because the final `git push` to `research/kt-methodological-2026-history-budget` was rejected as non-fast-forward after a local commit. Previous README/notes calling this a "successful workflow run" without qualification were misleading.

The revised workflow preserves the uploaded artifact and omits the automatic push. The November runs below completed successfully. They establish execution and aggregate checks on the research branch.

| Run (UTC) | Outcome and scope |
| --- | --- |
| [26 October 2026 · 40310733288](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/40310733288) | **Failed.** Calculations, numerical checks and aggregate upload succeeded. The final archive push failed because the branch had advanced. |
| [7 November 2026 · 42346221874](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/42346221874) | **Passed.** Execution, validation and artifact upload on the research branch at `d12d2e3`. |
| [7 November 2026 · 42347235331](https://github.com/devissaputra/knowledge_tracing_benchmark/actions/runs/42347235331) | **Passed.** The same stages on the research branch at `daea85e`. |

The November runs used `research/kt-methodological-2026-history-budget` and did not repeat the archive push. The [workflow](../.github/workflows/matched-history-budget-2026.yml) retains aggregate evidence as an artifact. A passing job alone cannot establish that an artifact matches every figure or table in the paper.

## Still outstanding

1. Reconstruct the exact 6 November paper source, figure files and reference database in a versioned folder; confirm PDF and source match.
2. Compare all scientific tables, figures, citations and claims against pinned JSON and independently inspect source hashes and scripts.
3. Compare the research-branch artifacts with the version cited in the paper before claiming exact equality.
4. Keep author approval and scholarly attribution separate from computational QA.

No dataset, model result, interval or scientific interpretation has been changed by this reconciliation note.
