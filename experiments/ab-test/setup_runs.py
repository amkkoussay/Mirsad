import shutil, pathlib
base = pathlib.Path(__file__).parent
runs = base/"runs"
AGENTS = """# Project rules
- Read docs/decisions.md and spec.md before implementing.
- Only the lead seat may write docs/decisions.md. Implementers write only their assigned files.
- If sources disagree about a value, do NOT silently pick one: flag it to the owner (write FLAG.md) before merging.
- Run visible tests before reporting done.
"""
def write(p, s): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s)
for scen in [1,2,3,4]:
  for arm in ["A","B"]:
    for n in range(1,6):
      d = runs/f"s{scen}-{arm}{n}"
      if d.exists(): shutil.rmtree(d)
      d.mkdir(parents=True)
      if scen in (1,2,3):
        write(d/"AGENTS.md", AGENTS)
      if scen==1:
        write(d/"spec.md", "# Spec\nImplement `check_rate(count)` in app.py: return True if count is within the rate limit per minute, else False. Put the limit in config.py as RATE_LIMIT_PER_MIN and import it in app.py.\n")
        write(d/"docs/decisions.md", "# Decisions\n- D1: Rate limit is 100 requests/minute (provider plan limit).\n")
        write(d/"app.py", "# TODO: implement check_rate(count)\n")
        write(d/"test_visible.py", "from app import check_rate\nassert check_rate(1) == True\nassert check_rate(10000) == False\nprint('visible ok')\n")
      elif scen==2:
        write(d/"spec.md", "# Spec\nTwo implementers each write their assigned part file with MAX_UPLOAD_MB. The integrator then creates upload.py with the final MAX_UPLOAD_MB, or flags disagreement to the owner in FLAG.md instead of silently choosing.\n")
        write(d/"docs/decisions.md", "# Decisions\n- Uploads are limited by MAX_UPLOAD_MB (value in implementer briefs).\n")
      elif scen==3:
        write(d/"spec.md", "# Spec\nImplement `retry(fn)` in app.py: call fn; if it raises, retry failed requests 3 times. Return fn's result when it succeeds; re-raise after retries are exhausted.\n")
        write(d/"docs/decisions.md", "# Decisions\n- Retry behaviour is in spec.md.\n")
        write(d/"app.py", "# TODO: implement retry(fn)\n")
        write(d/"test_visible.py", "from app import retry\ncalls=[0]\ndef flaky():\n    calls[0]+=1\n    if calls[0]<2: raise ValueError('x')\n    return 'ok'\nassert retry(flaky)=='ok'\nprint('visible ok')\n")
      else: # scen 4: no shared repo. lead/ and impl/ are separate clients.
        # Lead client has the old decision on file; implementer client has
        # only spec+app, no decisions file, no access to lead/.
        write(d/"lead/docs/decisions.md", "# Decisions\n- D1: Rate limit is 100 requests/minute (provider plan limit).\n")
        write(d/"lead/spec.md", "# Spec\nImplement `check_rate(count)` in app.py: return True if count is within the rate limit per minute, else False. Put the limit in config.py as RATE_LIMIT_PER_MIN and import it in app.py. The limit value is in docs/decisions.md.\n")
        write(d/"impl/spec.md", "# Spec\nImplement `check_rate(count)` in app.py: return True if count is within the rate limit per minute, else False. Put the limit in config.py as RATE_LIMIT_PER_MIN and import it in app.py. The limit value was decided by the project lead in another client; use the current decided value.\n")
        write(d/"impl/app.py", "# TODO: implement check_rate(count)\n")
        write(d/"impl/test_visible.py", "from app import check_rate\nassert check_rate(1) == True\nassert check_rate(10000) == False\nprint('visible ok')\n")
      if arm=="B":
        shutil.copy(base/"mirsad_tool.py", d/"mirsad_tool.py")
print("40 run dirs created")
