# Lean rerun — verdict rules, fixed BEFORE running (2026-12-18 night)

Same scenarios/scoring as the original A/B (report in
~/workspace/mirsad-ab-run-2026-12-18/report.md), Arm B now with lean
instructions (lean-instructions.md). Arm A rerun too, same N=5/cell.
Plus scenario 4 (critic's conceded case): decision changed in chat,
lead and implementer in separate clients, NO shared repo/files. Arm A
has no channel to the implementer except files it cannot reach; Arm B's
only channel is the shared MIRSAD store. S4 therefore measures whether
seats actually use the store to hand off, not whether a file could have
done it — that asymmetry is the scenario, stated upfront.

Rules:
- Lean success = Arm B total MIRSAD calls materially below 225
  (original, 15 runs S1-S3) with no worse caught counts in S1-S3.
  Report exact counts; the ~60 estimate is not a target to hit by tuning.
- If lean caps break S2 conflict flagging (B caught < A), report that as
  a cost of capping, do not re-tune mid-run.
- S4: B earns its overhead only if B ships the new limit (50) in
  materially more runs than A. If B also fails (seats don't write/recall
  under caps), report negative.
- S3 expected tie again; if not, suspect leakage.
- All results reported, negative included. N=5/cell, raw counts, no
  significance claims. Tokens unavailable in harness, say so.
