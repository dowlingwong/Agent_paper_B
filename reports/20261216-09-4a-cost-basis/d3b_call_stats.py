import json, glob, os, statistics, math, collections
BASE="/work/dwong/d3b_audit_20261210/staged-d3b-audit-20261210-a"
def pct(vals, p):
    s=sorted(vals)
    if not s: return None
    k=(len(s)-1)*p
    f=math.floor(k); c=math.ceil(k)
    if f==c: return s[int(k)]
    return s[f]*(c-k)+s[c]*(k-f)
def nearest_rank(vals, p):
    s=sorted(vals)
    if not s: return None
    import math as m
    idx=max(0, min(len(s)-1, m.ceil(p*len(s))-1))
    return s[idx]
arms=collections.defaultdict(lambda: {"campaigns":[]})
seen=set()
for arm in ("A3","A5"):
    for chunk in sorted(glob.glob(os.path.join(BASE, arm+"__*"))):
        for camp in sorted(glob.glob(os.path.join(chunk,"campaigns","*"))):
            ev=os.path.join(camp,"events.jsonl")
            if not os.path.exists(ev):
                continue
            if camp in seen:
                continue
            seen.add(camp)
            calls=[]; pt=[]; ct=[]
            with open(ev) as fh:
                for line in fh:
                    try: e=json.loads(line)
                    except Exception: continue
                    if e.get("event_type")!="llm_call": continue
                    p=e.get("payload") or {}
                    calls.append(1)
                    pt.append(p.get("prompt_tokens"))
                    ct.append(p.get("completion_tokens"))
            # keep only rows with numeric tokens
            valid=[(a,b) for a,b in zip(pt,ct) if isinstance(a,(int,float)) and isinstance(b,(int,float))]
            arms[arm]["campaigns"].append({
                "campaign": os.path.basename(camp),
                "chunk": os.path.basename(chunk),
                "llm_call_events": len(calls),
                "valid_token_calls": len(valid),
                "prompt_tokens_sum": sum(a for a,b in valid),
                "completion_tokens_sum": sum(b for a,b in valid),
                "prompt_tokens": [a for a,b in valid],
                "completion_tokens": [b for a,b in valid],
            })
out={"schema":"d3b_call_token_stats/v1","source_base":BASE,
     "percentile_method":"linear interpolation (numpy default); nearest-rank also shown",
     "arms":{}}
for arm in ("A3","A5","A3+A5"):
    rs = arms["A3"]["campaigns"]+arms["A5"]["campaigns"] if arm=="A3+A5" else arms[arm]["campaigns"]
    calls=[r["llm_call_events"] for r in rs]
    all_pt=[]; all_ct=[]
    for r in rs:
        all_pt.extend(r["prompt_tokens"]); all_ct.extend(r["completion_tokens"])
    out["arms"][arm]={
        "campaigns": len(rs),
        "llm_call_events": sum(calls),
        "calls_per_campaign": {"mean":statistics.mean(calls),"p95":pct(calls,0.95),"p95_nearest_rank":nearest_rank(calls,0.95),"max":max(calls),"min":min(calls)},
        "prompt_tokens_per_call": {"mean":statistics.mean(all_pt),"p95":pct(all_pt,0.95),"p95_nearest_rank":nearest_rank(all_pt,0.95),"max":max(all_pt),"min":min(all_pt)},
        "completion_tokens_per_call": {"mean":statistics.mean(all_ct),"p95":pct(all_ct,0.95),"p95_nearest_rank":nearest_rank(all_ct,0.95),"max":max(all_ct),"min":min(all_ct)},
        "prompt_tokens_total": sum(all_pt),
        "completion_tokens_total": sum(all_ct),
        "calls_with_valid_tokens": len(all_pt),
    }
# campaign-level totals for local consistency check
out["campaigns"]=[{k:v for k,v in r.items() if k not in ("prompt_tokens","completion_tokens")}|{"arm":arm} for arm in ("A3","A5") for r in arms[arm]["campaigns"]]
print(json.dumps(out, indent=1))
