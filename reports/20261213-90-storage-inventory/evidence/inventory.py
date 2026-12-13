import json, os, subprocess, sys
from pathlib import Path

MAIN = Path("/Users/wongdowling/Documents/agent_paper_B")
ASSIGNED = Path("/Users/wongdowling/Documents/agent_paper_B-workers/compute")
SUP = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor")
ACTIVE = {str(ASSIGNED), "/private/tmp/pb-compute-274-code", "/private/tmp/pb-compute-90"}

# registered worktrees
wt_out = subprocess.run(["git","-C",str(MAIN),"worktree","list","--porcelain"],capture_output=True,text=True,check=True).stdout
registered = []
for line in wt_out.splitlines():
    if line.startswith("worktree "):
        registered.append(line[len("worktree "):])
regset = set(registered)

paths = set()
# assigned and its direct hidden working dirs (one level)
paths.add(ASSIGNED)
for p in ASSIGNED.iterdir():
    if p.is_dir() and (p.name.startswith(".") or p.name.startswith("deliver")):
        paths.add(p)
# supervisor subtree entries (one level; and the root)
paths.add(SUP)
for p in SUP.iterdir():
    paths.add(p)
# /private/tmp pb* (top level only)
for p in Path("/private/tmp").glob("pb*"):
    paths.add(p)
# older main-repo worktrees created by the compute/ops line
for base in [MAIN/".claude-worktrees", MAIN/".claude/worktrees"]:
    if base.is_dir():
        for p in base.iterdir():
            if p.is_dir():
                paths.add(p)
# dedupe and drop paths inside another selected path (keep top-level)
sel = []
for p in sorted(paths, key=lambda x: (len(str(x)), str(x))):
    sp = str(p)
    if any(sp == q or sp.startswith(q.rstrip('/') + '/') for q in sel):
        continue
    sel.append(sp)

def run(argv):
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=120)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except Exception as e:
        return 99, "", str(e)

def du_kib(p):
    rc,out,_ = run(["du","-sk",p])
    if rc==0 and out:
        try: return int(out.split()[0])
        except: return -1
    return -1

rows=[]
for sp in sel:
    p=Path(sp)
    if not p.exists():
        continue
    size=du_kib(sp)
    is_reg = sp in regset
    gd=""; br=""; head=""; dirty=""; staged=""; unpushed=""; link=""
    if (p/".git").exists() or is_reg:
        rc,gd,_=run(["git","-C",sp,"rev-parse","--git-dir"])
        link = "OK" if rc==0 else "BROKEN"
        rc,head,_=run(["git","-C",sp,"rev-parse","--short","HEAD"])
        rc2,br,_=run(["git","-C",sp,"symbolic-ref","--short","-q","HEAD"])
        br = br if rc2==0 else "(detached)"
        rc,dirty,_=run(["git","-C",sp,"status","--porcelain"])
        dirty=str(len(dirty.splitlines())) if rc==0 else "?"
        rc,staged,_=run(["git","-C",sp,"diff","--cached","--name-only"])
        staged=str(len(staged.splitlines())) if rc==0 else "?"
        rc,unpushed,_=run(["git","-C",sp,"rev-list","HEAD","--not","--remotes","--count"])
        unpushed=unpushed if rc==0 else "?"
    # classify
    in_sup = sp == str(SUP) or sp.startswith(str(SUP)+"/")
    if sp in ACTIVE:
        status="ACTIVE"; reason="current round worktree / being written"
    elif in_sup:
        status="KEEP"; reason="compute ledger/resume state and evidence; must stay"
    elif dirty not in ("0","") or unpushed not in ("0",""):
        status="KEEP"; reason=f"dirty={dirty} unpushed={unpushed}; preserve or push first"
    else:
        status="DONE"; reason="clean and no local-only commits; safe to copy/verify/remove"
    rows.append(dict(path=sp,kib=size,registered="yes" if is_reg else "no",gitdir=link,
                     branch=br,head=head,dirty=dirty,staged=staged,unpushed=unpushed,
                     status=status,reason=reason))

tsv = Path("/private/tmp/pb-compute-90/inventory.tsv")
with tsv.open("w") as f:
    f.write("path\tKiB\tregistered_worktree\tgit_link\tbranch\tHEAD\tdirty_entries\tstaged_entries\tunpushed_commits\tstatus\treason\n")
    for r in rows:
        f.write("\t".join(str(r[k]) for k in ["path","kib","registered","gitdir","branch","head","dirty","staged","unpushed","status","reason"])+"\n")

print("rows",len(rows))
from collections import Counter
print(Counter(r["status"] for r in rows))
print("total KiB",sum(r["kib"] for r in rows))
print("registered",sum(1 for r in rows if r["registered"]=="yes"))
for r in rows:
    if r["status"]=="KEEP" and not r["path"].startswith(str(SUP)):
        print("KEEP-NONSUP",r["path"],r["dirty"],r["unpushed"],r["branch"])
