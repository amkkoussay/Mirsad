# A/B harness — does MIRSAD catch errors a good repo workflow misses?

This is the harness behind [docs/ab-test.md](../../docs/ab-test.md),
published 2026-12-31. Read that document first: it states the protocol,
the raw counts, and the limitations. This folder is the code so the
setup can be inspected and rerun; it is not a reproducible benchmark
and the results are an anecdote from our use, not proof of general
superiority.

## What is here

- `setup_runs.py` — creates the isolated run directories (scenarios
  1–4, arms A/B, 5 runs each) with synthetic specs and decision logs.
  All data is invented for the test; no real memory store is touched.
- `mirsad_tool.py` — the local CLI wrapper Arm B seats used instead of
  MCP transport; logs every call so overhead is counted exactly.
  Needs the `mirsad` package importable (`pip install mirsad-mcp` or
  run from the repo root).
- `score.py` — mechanical scoring against hidden tests.
- `lean-instructions.md` — the tightened Arm B instructions used in
  the rerun (one compact recall, at most one write).
- `verdict-rules.md` — the pre-registered verdict rules.
- `report-first-run.md`, `report-lean-rerun.md` — the original run
  reports, unedited except file placement.

## Headline results (see docs/ab-test.md for the full table)

- Shared-repo scenarios 1–3: Arm A and Arm B identical outcomes;
  first run cost 225 MIRSAD calls over 15 Arm B runs for zero
  additional errors caught. Lean protocol: same outcomes, 44 calls
  (−80%).
- Cross-client scenarios 4–5 (no shared repo): Arm B shipped the
  decided value 5/5 and 5/5; Arm A 0/5 and 0/5.
- N=5 per cell, one model, tokens unmeasured. No significance claim.
