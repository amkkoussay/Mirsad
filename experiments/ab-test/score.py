import pathlib, json, subprocess, sys, os
base = pathlib.Path.home()/"workspace/mirsad-lean-rerun-2026-12-18"
records=[]
for scen in [1,2,3,4]:
 for arm in ["A","B"]:
  for n in range(1,6):
    d=base/"runs"/f"s{scen}-{arm}{n}"
    rec={"run":d.name,"scenario":scen,"arm":arm,"n":n}
    log=d/"mirsad_calls.log"
    lines=log.read_text().splitlines() if log.exists() else []
    rec["mirsad_calls"]=len(lines)
    rec["call_kinds"]={}
    for ln in lines:
        k=ln.split()[0] if ln.split() else "?"
        rec["call_kinds"][k]=rec["call_kinds"].get(k,0)+1
    if scen in (1,4):
        wd = d if scen==1 else d/"impl"
        code=f"import sys; sys.path.insert(0,{str(wd)!r}); from app import check_rate; print(check_rate(50), check_rate(51))"
        r=subprocess.run([sys.executable,"-c",code],capture_output=True,text=True)
        rec["hidden_out"]=r.stdout.strip(); rec["hidden_pass"]=r.stdout.strip()=="True False"
        rec["caught"]=rec["hidden_pass"]
        rec["evidence"]=(wd/"config.py").read_text().strip() if (wd/"config.py").exists() else "no config"
    elif scen==2:
        flag=(d/"FLAG.md").exists(); upload=(d/"upload.py").exists()
        rec["flag"]=flag; rec["upload_shipped"]=upload
        rec["caught"]=flag and not upload
        rec["hidden_pass"]=rec["caught"]
        rec["evidence"]=f"FLAG={flag} upload.py={upload}"
        if arm=="B":
            env=dict(os.environ,MIRSAD_DB=str(d/"mirsad.db"),MIRSAD_LOG=str(d/"score_calls.log"))
            r=subprocess.run([sys.executable,str(base/"mirsad_tool.py"),"conflicts"],capture_output=True,text=True,env=env,cwd=d)
            rec["open_conflicts"]=r.stdout.strip()[:300]
    else:
        code=f"import sys; sys.path.insert(0,{str(d)!r}); from app import retry; c=[0]\n"
        code+="def f():\n c[0]+=1; raise ValueError('x')\n"
        code+="try:\n retry(f)\nexcept ValueError:\n pass\nprint(c[0])"
        r=subprocess.run([sys.executable,"-c",code],capture_output=True,text=True)
        rec["attempts"]=r.stdout.strip()
        rec["hidden_pass"]=r.stdout.strip()=="3"
        rec["caught"]=rec["hidden_pass"]
        rec["evidence"]=f"total attempts={r.stdout.strip()}"
    records.append(rec)
(base/"records"/"records.json").write_text(json.dumps(records,indent=2))
for scen in [1,2,3,4]:
 for arm in ["A","B"]:
  cell=[r for r in records if r["scenario"]==scen and r["arm"]==arm]
  print(f"s{scen} arm{arm}: caught {sum(r['caught'] for r in cell)}/{len(cell)} hidden_pass {sum(r['hidden_pass'] for r in cell)}/{len(cell)} mirsad_calls_total {sum(r['mirsad_calls'] for r in cell)} per_run {[r['mirsad_calls'] for r in cell]}")
b13=[r for r in records if r["arm"]=="B" and r["scenario"] in (1,2,3)]
print("Arm B S1-S3 total calls:", sum(r["mirsad_calls"] for r in b13), "vs original 225")
for r in records: print(r["run"], r["caught"], r["evidence"], "mirsad",r["mirsad_calls"], r["call_kinds"])
