# J07 — Scoped novelty assessment

Review date: 2026-12-25.

## Sources
- Gervet et al. (2020), https://doi.org/10.5281/zenodo.4143614
- Sarsa, Leinonen and Hellas (2022), https://doi.org/10.5281/zenodo.7086179
- Lee (2023), https://educationaldatamining.org/edm2023/proceedings/2023.EDM-short-papers.28/index.html
- Polydoros (2026), replication package https://zenodo.org/records/22116742 and corrected version DOI 10.5281/zenodo.22131530.

## Assessment
Prior literature already investigates model rankings, sequence-length choices, simple baselines, reproducibility and cross-cohort stability. These broad themes are not novel. Polydoros's replication record describes corrected 2009 and official 2015 datasets, common evaluation procedures, five model families and learner-clustered uncertainty. The full accompanying manuscript was not located; the comparison is restricted to the available replication record and previously inspected package documentation.

The defensible contribution is the combination of a learner-level source discrepancy audit (817 of 4148 shared learners), explicit target-level matched prior-response windows, an order-aware logistic comparator and a held-out extension across five history budgets and multiple model families. The Stage 4 primary GRU-minus-logistic Brier contrast is approximately -0.000519 with a 95% learner-cluster bootstrap interval spanning zero. Do not infer superiority, equivalence or a causal architecture effect. The Stage 3/4 reversal cannot be attributed exclusively to cohort because seed and design differences remain. The reproduction is computational, not independent external replication.

## Proposed manuscript positioning (requires author review)
This study extends existing knowledge-tracing evaluation research by combining a learner-level audit of source construction with target-level control of available response history. Rather than proposing a new architecture, it examines whether comparisons between transparent and neural predictors remain stable when the observable history is explicitly bounded. The findings are conditional on the evaluated datasets, models and protocols.

## Disposition
Scoped literature comparison and proposed contribution framing completed. No first-ever claim, exhaustive originality certification or plagiarism-free claim is supported. Full Polydoros manuscript review and final manuscript integration remain outstanding. External similarity screening has not been performed. Final author approval is required.
