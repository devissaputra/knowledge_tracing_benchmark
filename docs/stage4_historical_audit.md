# Historical cohort audit
Date: 2026-12-24. Scope: nine historical branch-tip snapshots, not all deleted commits or private/local executions.

The official source audit (run 51493343385) and data preparation (51498642282) passed. Reconstructed cohorts use seeds 20261022, 20261023, 20261026 and sizes 5000, 5000, 4000. Candidate remainder 5840, split 4088/876/876, disjoint from reconstructed cohorts.

Historical branch-tip blob comparison:
- confirmatory_2015.py c260f406a76a63fb695c2fa146ecc196b0fce17b
- confirmatory_2015_stage2.py 568d87e97ff1c5c78df526e7e5171b32efeac2f2
- matched_history_budget_2026.py 6487791cc486219f4945047ea32349633474b75c
- independent_paper1_2015.py 1b855dc27a248ccb3c926b9211988d63788d723a

The independent reproduction reconstructs the same three samples. The robustness loader uses pinned ASSISTments 2009, not official 2015. Identical principal script blobs across inspected tips support consistency but do not prove absence of other historical use.

Empirical runner synthetic verification and missing-approval guard passed in run 51501463565. No new official holdout predictions were generated.

Before freeze: author must disclose any additional 2015 experiments outside the inspected repository evidence. If independence cannot be established, revise the protocol to explicitly label the cohort as disjoint from documented samples only, rather than claiming a previously unused cohort. No unconditional independence certification is issued.
