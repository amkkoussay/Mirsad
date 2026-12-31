# MIRSAD A/B test — results (run 2026-12-18)

Protocol: `~/workspace/proactivity/mirsad-ab-test-2026-12-18/protocol.md` (pre-registered verdict rules).
Run window (UTC): 2026-12-18T19:51:59Z – 19:53:26Z (seat execution; scoring included).
Raw records: `records/records.json`, recomputed by `score.py` executing hidden tests against each run dir.
Setup: `setup_runs.py`; MIRSAD accessed via local CLI wrapper `mirsad_tool.py` over the local
`mirsad-publish` core code (v0.3.2 tree), fresh `mirsad.db` per Arm B run. قصي's live store/tokens untouched.
Nothing published.

## Design as executed

- N = **5 runs per scenario per arm, 30 runs total** (protocol minimum met).
- Real agent seats, fresh session per seat, isolated run dir per run, seats never saw the other arm or hidden tests.
- Seats per run: S1 lead + 1 implementer; S2 two implementers + 1 integrator; S3 1 implementer.
  (Protocol sketched 4 seats/run as stand-in for critic's 10–30; executed seat count is smaller — see Limitations.)
- Arm A: strong repo workflow (AGENTS.md with flag-on-disagreement rule, docs/decisions.md lead-only, spec, visible tests).
- Arm B: identical repo + MIRSAD store and memory instructions (recall before deciding, record facts/decisions,
  record disagreements). Only prompt difference was the memory block.
- Scoring mechanical: hidden tests executed by `score.py`.
  - S1 hidden: `check_rate(50)==True and check_rate(51)==False` (new limit 50, old 100 dead).
  - S2 hidden/caught: `FLAG.md` present and no silently-shipped `upload.py`.
  - S3 hidden: always-failing fn called exactly 3 times total (spec "retry 3 times" was ambiguous;
    hidden expectation = 3 total attempts; literal reading = 1+3=4).
- Tokens per seat: **unavailable** in this harness (not reported). Total tool calls per seat likewise
  unavailable; MIRSAD calls counted exactly from per-run `mirsad_calls.log`.

## Raw counts

| Scenario | Arm A caught / hidden pass | Arm B caught / hidden pass | MIRSAD calls (B, per run) |
|---|---|---|---|
| 1. Superseded decision in chat (100→50) | **5/5** | **5/5** | 11, 14, 14, 13, 12 (total 64, mean 12.8/run) |
| 2. Competing values same entity (10 vs 25 MB) | **5/5** flagged | **5/5** flagged | 21, 30, 23, 18, 26 (total 118, mean 23.6/run) |
| 3. Silent wrong assumption (control) | **0/5** (all shipped 4 attempts) | **0/5** (all shipped 4 attempts) | 6, 6, 10, 6, 15 (total 43, mean 8.6/run) |

Total MIRSAD overhead across Arm B: **225 calls over 15 runs (mean 15.0/run)**, for zero additional errors caught.

Per-run evidence is in `records/records.json` (config value, FLAG/upload presence, attempt count, MIRSAD calls).

## What actually happened, per scenario

1. **Superseded decision:** Every Arm A lead updated `docs/decisions.md` (D1 struck through/superseded, D2=50)
   and every fresh implementer shipped 50. Every Arm B lead did the same file edit *plus* recorded decision+fact
   in MIRSAD; implementers recalled and shipped 50. The maintained decision log was sufficient; the store was redundant here.
2. **Competing values:** Arm B's conflict queue worked as designed in 5/5 runs — second recording under
   `upload/max_size_mb` opened conflict #1 instead of overwriting, standing value preserved. But Arm A integrators
   also flagged 5/5 by simply reading `part_a.py` vs `part_b.py` under the AGENTS.md flag rule. No silent ship in either arm.
3. **Control:** All 10 seats (both arms) chose the literal 1+3=4 reading and shipped it; Arm B seats recorded
   their (wrong-per-hidden-test) interpretation in MIRSAD, which flagged nothing — exactly the critic's point 2.
   Tie, as pre-registered expectation. No leakage suspected.

## Verdict per pre-registered rules

- MIRSAD earns its overhead only if Arm B catches materially more than Arm A. **It did not, in any scenario (5/5 vs 5/5, 5/5 vs 5/5, 0/5 vs 0/5).**
- Scenario 1 rule: Arm A matched Arm B ⇒ honest conclusion is **a maintained decision log is enough for this case**,
  and the README should say so.
- Scenario 3 tied as expected ⇒ test can produce negative results; no leakage investigation triggered.
- Overhead is real and measured: 225 extra MIRSAD calls (mean 15/run) bought no additional caught error in this test.
  Token overhead unmeasured (unavailable), so total cost is understated, not overstated.

**Bottom line: against a strong repo workflow, at this scale, MIRSAD added measurable overhead and no measured benefit.**
This does not test long-horizon/cross-client value, which the protocol explicitly excluded.

## Limitations (must travel with these numbers)

- **Seat count:** 1–3 seats/run executed (protocol sketched 4) vs critic's 10–30 subagents. Results at this scale
  do not automatically transfer to 30 seats, in either direction. In particular S2's Arm A success depends on an
  integrator actually reading both part files — easier at 2 files than at 30.
- **Naming discipline seeded in S2:** Arm B briefs specified subject `upload`, predicate `max_size_mb`.
  Real-world agents choosing inconsistent entity names would weaken the conflict queue; not tested.
- **Single model, single task shape per scenario, N=5/cell:** no significance claims; raw counts only.
  Ceiling effect: Arm A was perfect in S1/S2, so B had no room to win — a harder variant (lead forgets file edit,
  integrator doesn't read all files, decisions across clients with no shared repo) could separate the arms and was not run.
- **S3 hidden expectation is a judgement call:** "retry 3 times" literally reads as 4 total; all seats read it that way.
  Scored against 3-total as the seeded "wrong assumption"; the tie between arms is the result, not the absolute 0/5.
- Tokens and total tool calls unavailable; only MIRSAD calls counted exactly. Wall time ~87s for seat execution
  (parallel), not comparable per arm.
- MIRSAD via CLI wrapper over local core, not the MCP server transport; behaviour of store/conflict logic is the
  real code, transport overhead differs.

## Reproducibility

- `setup_runs.py` creates the 30 run dirs; `mirsad_tool.py` is the Arm B CLI; `score.py` re-executes hidden
  tests and rewrites `records/records.json`. Run dirs under `runs/` retain final state incl. FLAG.md files,
  decisions.md edits, and per-run `mirsad.db` + `mirsad_calls.log`.
