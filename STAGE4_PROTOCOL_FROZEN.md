# Stage 4 protocol for author review
Status: author approved 2026-12-24. Frozen design; no holdout results.

Primary question: Does GRU minus order-aware logistic interaction-weighted Brier loss at K=20 persist in a cohort disjoint from documented prior samples?
Official 2015 source checksum and partitions are those verified by runs 51493343385 and 51498642282. 4088 training, 876 validation, 876 test learners. Author confirmed no additional independent experiments; historical branch-tip audit limitations apply. Use log_id as ordering proxy, sequence_id as skill proxy, targets t>=1.

Models: global and skill priors (training only); count and ordered logistic (existing fixed configuration); window-reset BKT (81 fixed validation candidates, no EM or training fit); GRU, bounded DKT-style LSTM, SAKT-style attention, AKT-inspired distance-decay attention (not canonical reproductions). All use current skill and at most K preceding skill/outcome pairs, with K=1,5,10,20,50. Train-only vocabulary, unknown skill handling as implemented. Neural seeds 42–46, Adam .002, batch 256, maximum 12 epochs, validation BCE checkpoint, patience 3, improvement threshold 1e-5, CPU deterministic algorithms. No test-driven tuning. 125 configurations.

Primary inference: mean of five seed-specific GRU squared losses minus ordered logistic squared loss, interaction-weighted, paired learner-cluster percentile bootstrap 5000 draws seed 20261224, conditional on fitted models. Positive favors logistic. Secondary metrics and window/model comparisons descriptive, no multiplicity-adjusted claims. No practical equivalence or causal claims. Report seed variability, eligible target counts, calibration, learner-weighted Brier, runtime and selection diagnostics.

Failure policy: stop on checksum, overlap, alignment, nonfinite output, convergence or execution failure. Preserve logs; no silent post-holdout amendments. Aggregate outputs only. Freeze exact code and protocol before execution. Literature verification and latest runner diagnostic test still pending; author approval does not constitute scientific clearance.
