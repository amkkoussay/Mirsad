"""Issue #50: mark a fact as closed by a decision.

record_decision(closes_facts=[ids]) closes standing facts atomically
with the decision; each fact keeps closed_by_decision_id so timeline/
recall can say WHY it left current results. Same-agent closure is
free; cross-agent closure needs owner scope (else it would bypass
the pending-challenger / owner-ruling protection). Decision-first
only — no retro-linking surface in this prototype.

Run: python3 tests/test_closed_by_decision.py (exits non-zero on failure)
"""

import os
import sqlite3
import sys
import tempfile

os.environ["MIRSAD_DB"] = os.path.join(tempfile.mkdtemp(), "mcp.db")
for var in ("MIRSAD_TOKEN", "MIRSAD_AGENT_TOKENS", "MIRSAD_AGENT"):
    os.environ.pop(var, None)
sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

from mirsad.core import Mirsad, SCHEMA_VERSION  # noqa: E402

failures = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name
          + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


def raises(fn, *args, **kw):
    try:
        fn(*args, **kw)
    except Exception as e:  # noqa: BLE001 - test helper
        return e
    return None


m = Mirsad(os.path.join(tempfile.mkdtemp(), "t.db"))
check("schema version is 9", SCHEMA_VERSION == 9
      and m.version_info()["schema_version"] == 9
      and m._stored_schema_version(m.db) == 9)

# --- same-agent close: the headline path ---------------------------
r = m.remember_fact("Proj", "cache", "Redis maybe",
                    source_agent="agent-a", verification="verified")
fid = r["fact_id"]
m.attest_fact(fid, "agent-b", "disputed")
did = m.record_decision("Use Postgres", "agent-a",
                        closes_facts=[fid], scope="write")
tl = [f for f in m.timeline("Proj") if f["id"] == fid][0]
check("same-agent close: no longer current, link recorded",
      m.current_fact("Proj", "cache") is None
      and tl["closed_by_decision"] == did
      and tl["valid_to"] is not None and not tl["currently_valid"])
check("valid_to is the decision's made_at",
      tl["valid_to"] == m.get_decision(did)["made_at"])
check("closed fact unindexed from search",
      m.db.execute("SELECT COUNT(*) FROM search_index "
                   "WHERE body LIKE '%Redis maybe%'").fetchone()[0] == 0)
check("get_decision + JSON export carry closes_facts",
      m.get_decision(did)["closes_facts"] == [fid]
      and m.export_decisions()[0]["closes_facts"] == [fid])
check("recall still surfaces the closed fact with its link",
      any(f["id"] == fid and f["closed_by_decision"] == did
          for f in m.recall("Redis maybe")["facts"]))
snap = m.graph_snapshot()
check("graph: closes edge + decision detail, fact off the map",
      any(e["label"] == "closes cache"
          and e["source"] == f"dec:{did}" for e in snap["edges"])
      and snap["details"][f"dec:{did}"]["closes_facts"] == [fid]
      and all("Redis maybe" not in str(n) for n in snap["nodes"]))
check("markdown mirror names the closed fact",
      f"#{fid}" in m.export_markdown())
check("verification + attestations unchanged by closure",
      tl["verification"] == "verified"
      and tl["attestations"]["disputed_by"] == ["agent-b"])

# Superseding the closing decision does not reopen the fact.
did2 = m.record_decision("Use SQLite instead", "agent-a",
                         supersedes=did)
tl = [f for f in m.timeline("Proj") if f["id"] == fid][0]
check("superseded closing decision: fact stays closed, link kept",
      m.current_fact("Proj", "cache") is None
      and tl["closed_by_decision"] == did
      and m.get_decision(did)["status"] == "superseded")

# --- governance: cross-agent closure --------------------------------
r = m.remember_fact("Proj", "queue", "Kafka", source_agent="agent-a")
qfid = r["fact_id"]
err = raises(m.record_decision, "Drop Kafka", "agent-b",
             closes_facts=[qfid], scope="write")
check("cross-agent close with write scope rejected",
      isinstance(err, PermissionError) and "agent-a" in str(err),
      str(err))
check("rejected cross-agent close: fact standing, no decision",
      m.current_fact("Proj", "queue")["object"] == "Kafka"
      and m.stats()["decisions"] == 2)
did3 = m.record_decision("Drop Kafka (owner ruling)", "agent-b",
                         closes_facts=[qfid], scope="owner")
check("cross-agent close with owner scope lands",
      m.current_fact("Proj", "queue") is None
      and m.get_decision(did3)["closes_facts"] == [qfid])
r = m.remember_fact("Proj", "db", "MySQL", source_agent="agent-a")
m.record_decision("Legacy close", "agent-b",
                  closes_facts=[r["fact_id"]])  # scope=None
check("legacy/unbound caller: honor-system as before",
      m.current_fact("Proj", "db") is None)

# --- validation ------------------------------------------------------
r = m.remember_fact("Proj", "lang", "Python", source_agent="agent-a")
lfid = r["fact_id"]
for label, kw in [
        ("proposed decision", {"status": "proposed"}),
        ("rejected decision", {"status": "rejected"})]:
    err = raises(m.record_decision, "Maybe", "agent-a",
                 closes_facts=[lfid], scope="write", **kw)
    check(f"{label} cannot close facts", err is not None
          and m.current_fact("Proj", "lang") is not None)
err = raises(m.record_decision, "Atomic", "agent-a",
             closes_facts=[lfid, 999999], scope="write")
check("one bad id rolls back decision AND the good closure",
      err is not None
      and m.current_fact("Proj", "lang")["object"] == "Python"
      and all(d["title"] != "Atomic" for d in m.export_decisions()))
err = raises(m.record_decision, "Again", "agent-a",
             closes_facts=[fid], scope="owner")
check("already-closed fact rejected (no retro-linking)",
      err is not None and "already closed" in str(err), str(err))
# Pending challenger: agent-b challenges agent-a's standing value.
ch = m.remember_fact("Proj", "lang", "Rust", source_agent="agent-b")
err = raises(m.record_decision, "Close challenger", "agent-b",
             closes_facts=[ch["fact_id"]], scope="owner")
check("pending challenger cannot be closed by decision",
      err is not None and "pending" in str(err), str(err))
# Standing fact WITH an open conflict: allowed, conflict stays open.
did4 = m.record_decision("Drop Python claim", "agent-a",
                         closes_facts=[lfid], scope="write")
check("standing fact with open conflict closes, conflict stays",
      m.current_fact("Proj", "lang") is None
      and len(m.open_conflicts()) == 1
      and m.get_decision(did4)["closes_facts"] == [lfid])
for label, bad in [("bool id", [True]), ("string id", ["3"]),
                   ("zero id", [0]), ("not a list", 3),
                   ("oversized list", list(range(1, 1002)))]:
    err = raises(m.record_decision, "Bad", "agent-a",
                 closes_facts=bad, scope="write")
    check(f"closes_facts rejects {label}", err is not None)
r = m.remember_fact("Proj", "os", "Linux", source_agent="agent-a")
did5 = m.record_decision("Dedupe", "agent-a",
                         closes_facts=[r["fact_id"], r["fact_id"]],
                         scope="write")
check("duplicate ids deduped",
      m.get_decision(did5)["closes_facts"] == [r["fact_id"]])
# Future valid_from: closing must not create a negative window —
# valid_to clamps at valid_from, expired_at stays the decision time.
future = 4102444800.0  # 2100-01-01 UTC
r = m.remember_fact("Proj", "roadmap", "v2 ships", source_agent="agent-a",
                    valid_from=future)
did6 = m.record_decision("Cancel v2", "agent-a",
                         closes_facts=[r["fact_id"]], scope="write")
tl = [f for f in m.timeline("Proj") if f["id"] == r["fact_id"]][0]
raw = m.db.execute(
    "SELECT valid_from, valid_to, expired_at FROM facts WHERE id=?",
    (r["fact_id"],)).fetchone()
made = m.db.execute(
    "SELECT made_at FROM decisions WHERE id=?", (did6,)).fetchone()[0]
check("future valid_from: valid_to clamped, no negative window",
      raw["valid_from"] == future
      and raw["valid_to"] == future
      and raw["valid_to"] >= raw["valid_from"]
      and tl["closed_by_decision"] == did6
      and raw["expired_at"] == made)

# --- purge ------------------------------------------------------------
m.purge_matching(terms=["Drop Kafka (owner ruling)"])
tl = [f for f in m.timeline("Proj") if f["id"] == qfid]
check("purge of closing decision nullifies link, history stays",
      len(tl) == 1 and tl[0]["closed_by_decision"] is None
      and tl[0]["valid_to"] is not None)
m.purge_matching(terms=["Kafka"])
check("purge of the closed fact itself is clean",
      all(f["id"] != qfid for f in m.timeline("Proj")))

# --- migration v8 -> v9 ----------------------------------------------
d = tempfile.mkdtemp()
path = os.path.join(d, "legacy.db")
lm = Mirsad(path)
lr = lm.remember_fact("Old", "claim", "standing",
                      source_agent="agent-a")
lm.db.close()
raw = sqlite3.connect(path)
raw.execute("DROP INDEX idx_facts_closed_by")
raw.execute("ALTER TABLE facts DROP COLUMN closed_by_decision_id")
raw.execute("UPDATE meta SET v=8 WHERE k='schema_version'")
raw.commit()
raw.close()
lm2 = Mirsad(path)
check("v8 database migrates to v9, legacy rows NULL",
      lm2._stored_schema_version(lm2.db) == 9
      and "closed_by_decision_id" in lm2._columns(lm2.db, "facts")
      and lm2.timeline("Old")[0]["closed_by_decision"] is None
      and lm2.current_fact("Old", "claim")["object"] == "standing")
check("reopen is a no-op",
      Mirsad(path)._stored_schema_version(lm2.db) == 9)
_ = lr

# --- MCP layer: bound seats + namespaces ------------------------------
import mirsad.mcp_server as S  # noqa: E402
from mirsad.agent_tokens import parse_agent_tokens  # noqa: E402

S._AGENT_TOKENS = parse_agent_tokens(
    "claude:claude-token-0123456789abcdef:write,"
    "boss:boss-token-0123456789abcdef01:owner,"
    "scoped:scoped-token-0123456789abcd:write@projx")
S._TOKEN = None


def as_seat(token):
    ident = S._authenticate(
        {b"authorization": f"Bearer {token}".encode()})
    return S._IDENTITY.set(ident)


reset = as_seat("claude-token-0123456789abcdef")
out = S.remember_fact("ProjX", "cache", "Redis", agent="claude")
cfid = out["fact_id"]
res = S.record_decision("Settle cache", agent="claude",
                        closes_facts=[cfid, cfid])
check("MCP same-seat close returns closed_fact_ids deduped",
      res["closed_fact_ids"] == [cfid]
      and S.m.current_fact("ProjX", "cache") is None)
out = S.remember_fact("OtherProj", "queue", "Kafka", agent="claude")
qfid2 = out["fact_id"]
S._IDENTITY.reset(reset)

reset = as_seat("scoped-token-0123456789abcd")
err = raises(S.record_decision, "Outside", agent="scoped",
             entities=["projx"], closes_facts=[qfid2])
check("MCP namespace seat cannot close outside fact by id",
      isinstance(err, PermissionError), str(err))
S._IDENTITY.reset(reset)

# Cross-agent via MCP: boss (owner scope) closes claude's fact.
reset = as_seat("boss-token-0123456789abcdef01")
res = S.record_decision("Owner settles queue", agent="boss",
                        closes_facts=[qfid2])
check("MCP owner-scope seat closes another seat's fact",
      res["closed_fact_ids"] == [qfid2]
      and S.m.current_fact("OtherProj", "queue") is None)
S._IDENTITY.reset(reset)

if failures:
    print(f"\n{len(failures)} FAILURES: {failures}")
    sys.exit(1)
print("\nall closed-by-decision checks passed")
