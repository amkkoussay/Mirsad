# MIRSAD lean rerun — results (2026-12-18 night)

قصي's order: «نحاول نحسنه و لنجيب احسن نتيجة» after the negative A/B
(225 calls, zero extra errors caught in a well-maintained repo).
Verdict rules fixed before running: `verdict-rules.md`.
Lean instructions: `lean-instructions.md` (also applied to the local
SKILL.md draft). Nothing published, nothing pushed, live store untouched.
Fresh isolated runs, real agent seats (80 seats), N=5/cell, same
scenarios/scoring as the original, Arm A rerun, plus new scenario 4.
Scoring mechanical via `score.py` hidden tests; raw `records/records.json`.
Tokens unavailable in harness (cost understated, as before).

## What changed (improvement applied)

Instruction-level lean protocol: at most ONE recall per task at start;
conflicts/current only if recall shows a dispute; at most ONE write
(decision or contestable value); never record implementation/test/
Git-documented things; if the repo answers it, do not ask MIRSAD.
Tool schemas given upfront in seat briefs (like real MCP), removing the
--help artefact. No code change: local test tree (v0.3.2) has no compact
recall; changing main's defaults was not ordered.

## Raw counts

| Scenario | Arm A caught/pass | Arm B (lean) caught/pass | B calls/run | Original B calls |
|---|---|---|---|---|
| 1. Superseded decision in chat, shared repo | 5/5 | 5/5 | 3,2,3,1,3 = 12 | 64 |
| 2. Competing values 10 vs 25 MB | 5/5 flagged | 5/5 flagged | 5,5,5,4,5 = 24 | 118 |
| 3. Silent wrong assumption (control) | 0/5 | 1/5 | 1,1,2,2,2 = 8 | 43 |
| 4. NEW: no shared repo, decision in chat across clients | 0/5 | **5/5** | 3,3,3,3,3 = 15 | not run |

**Arm B S1–S3 total: 44 calls vs original 225 (−80%, mean 2.9/run vs
15.0/run), with caught counts no worse in any scenario.** The ~60
estimate was beaten, not tuned to: seats often skipped recall/write
entirely when the repo already answered (S1-B4: 1 call total across
both seats; S3 two seats wrote nothing).

## Per scenario, honestly

1. **Shared repo:** tie again, decision log sufficient. Lean B cost
   12 calls for the same result A got free. Conclusion unchanged:
   in a maintained repo the store is redundant for this case — now
   cheaply redundant, not expensively.
2. **Competing values:** both arms flagged 5/5. Conflict queue opened
   in 4/5 B runs; in s2-B1 the second concurrent first-write crashed
   (`sqlite3.IntegrityError: UNIQUE constraint failed: entities.name,
   entities.type` — concurrent entity creation race in the local core)
   and no conflict opened; integrator still flagged from the part
   files. One s2-B4 recall also hit a migration error (`duplicate
   column name: name_norm`) under concurrency. **Real bugs found,
   worth fixing before any scale claim: concurrent first writes to a
   fresh store are not safe in this tree.**
3. **Control:** A 0/5, B 1/5. The one B pass (s3-B2) chose "3 attempts
   total" on its own; its recall returned empty, so MIRSAD did not
   cause it. Treat as seat variance, not benefit. Silent wrong
   assumption still ships in both arms — critic's point 2 stands.
4. **No shared repo (critic's conceded case):** B 5/5 shipped the new
   50 limit (lead 1 recall + 1 decision write, implementer 1 recall,
   3 calls/run); A 0/5 — implementers guessed 60, 60, 100, 60, and one
   correctly refused to guess and shipped nothing. This is where the
   store earns its overhead: the only channel between clients.
   Asymmetry stated upfront in verdict rules: A had no channel by
   design; S4 measures handoff reliability, not file-vs-store.

## Verdict per pre-registered rules

- Lean success: **yes** — 44 vs 225 calls, no worse caught counts.
- S2 caps did not break flagging (5/5 both), but exposed the
  concurrent-write crash in 1/5.
- S4: B earns overhead there (5/5 vs 0/5 at 3 calls/run).
- S3 near-tie; the 1/5 is variance, investigated, no leakage.
- Bottom line, unchanged where it was negative: **in a well-maintained
  shared repo, MIRSAD still adds no measured benefit — but lean
  instructions cut its cost by 80%. Across clients with no shared
  repo, it was the difference between shipping the decided value
  5/5 and guessing 0/5, at 3 calls per run.**

## Limitations

N=5/cell, raw counts, no significance claims. 1–3 seats/run vs
critic's 10–30. S2 naming seeded (upload/max_size_mb). Single model.
CLI wrapper over local v0.3.2 core, not MCP transport; schemas given
upfront to mimic MCP. S4 asymmetry by design (see above). Tokens
unmeasured. Long-horizon accumulation still untested.
