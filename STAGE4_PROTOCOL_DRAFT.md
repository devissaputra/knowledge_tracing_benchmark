# Stage 4 journal extension: protocol draft (2026-12-24)

Status: draft, not frozen, no new outcomes evaluated. Author approval, literature review, cohort audit and implementation tests are required before freezing. Target: Journal of Educational Data Mining (provisional).

## Questions
Primary: Does the paired Brier-score difference between window GRU and order-aware logistic regression persist on a previously unused learner cohort at K=20?
Secondary: How does the difference vary with K in {1,5,10,20,50}, model representation and training seed? These comparisons are exploratory unless separately prespecified.

## Cohort
Verify official ASSISTments 2015 SHA-256 75e1f46131d5897a388c82411bc3032279899cb1f1e66a9043354d41234407a0. Reconstruct all three previous samples using exact archived code and audit every other experiment for overlap. Expected remainder 5840, not yet verified. Abort if overlap cannot be excluded. Use sorted learner IDs and deterministic split seed 20261224; proposed 4088/876/876 train/validation/test if remainder confirmed. Retain cohort and split hashes; no learner IDs published. Report exclusions and learners with no eligible targets. Chronology by log_id, explicitly qualified as an ordering proxy. No claim of external replication.

## Models and information
Core: count logistic, ordered logistic, window GRU; additional candidates: global and skill priors, window-recomputed BKT, DKT, SAKT and AKT only if faithful bounded-history implementations and validation-only tuning are feasible. All predict identical targets t>=1 with current skill and preceding min(K,t) skill/outcome pairs only. No target outcome or future event. Train-only vocabulary and preprocessing. Report unknown-skill handling, parameter counts, training time, tuning budget and hardware. Use validation only for model selection. Neural seeds 42, 43, 44, 45, 46; deterministic baselines once per window. Freeze architecture, tuning grid, seed aggregation and failure policy before test access.

## Estimands
Primary proposed contrast: GRU minus ordered logistic, K=20, interaction-weighted Brier, averaged over prespecified neural seeds (average losses, not ensemble probabilities). Paired learner-cluster bootstrap, 5000 replicates, fixed seed 20261224, percentile 95% CI conditional on trained models; report seed-specific differences separately. Positive difference favors logistic. Report absolute and relative differences; no practical-equivalence claim without justified margin. Secondary: AUC, log loss, calibration, learner-weighted Brier, rank stability and history-budget contrasts; descriptive intervals and explicit multiplicity caveat. No causal or instructional-benefit claims.

## Release gates
Check source bytes, exclusion counts, exact cohort reconstruction, disjoint partitions, identical explicit target keys and labels across models/windows/seeds, prefix invariance under target/future mutation, train-only fit, finite probabilities within [0,1], convergence, valid bootstrap draws, and complete diagnostics. Fail closed on any critical violation; preserve failures. Test synthetic fixtures before touching holdout. Freeze protocol and code commit before evaluating test. Publish aggregate metrics, environment lock, workflow logs and manuscript-to-result mapping. No silent changes after holdout evaluation; disclose amendments and label subsequent analyses exploratory.

## Outstanding before freeze
Verify novelty and citations; confirm all earlier cohorts; justify primary contrast and uncertainty procedure; decide feasible model set and tuning budgets; implement and test; obtain author approval. No new findings are claimed.
