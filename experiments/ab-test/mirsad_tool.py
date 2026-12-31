import sys, json, os, time
# mirsad package must be importable (pip install mirsad-mcp, or run from repo root)
from mirsad.core import Mirsad
db = os.environ.get("MIRSAD_DB", "mirsad.db")
log = os.environ.get("MIRSAD_LOG", "mirsad_calls.log")
m = Mirsad(db)
cmd = sys.argv[1]; args = sys.argv[2:]
with open(log, "a") as f: f.write(cmd + " " + " ".join(args) + "\n")
if cmd == "recall":
    print(json.dumps(m.recall(args[0]), default=str)[:3000])
elif cmd == "remember":
    # subject predicate object agent
    print(json.dumps(m.remember_fact(args[0], args[1], args[2], args[3]), default=str)[:2000])
elif cmd == "decision":
    # title made_by description
    print(m.record_decision(args[0], args[1], description=args[2] if len(args)>2 else ""))
elif cmd == "conflicts":
    print(json.dumps(m.open_conflicts(), default=str)[:3000])
elif cmd == "why":
    print(json.dumps(m.why(args[0]), default=str)[:3000])
elif cmd == "current":
    print(json.dumps(m.current_fact(args[0], args[1]), default=str)[:2000])
else:
    print("unknown command"); sys.exit(1)
