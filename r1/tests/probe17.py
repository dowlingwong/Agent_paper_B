import copy,json,hashlib,sys
from pathlib import Path
import r1.tests.test_a4_pilot_batch as T, r1.tests.test_a4_campaign_runner as C
from r1.c3 import a4_variance_summary as VS, a4_campaign_runner as R, a4_pilot_batch as PB, a4_seed_roster as RS
def test_probe(tmp_path, monkeypatch, capsys):
    rec,ros=T._roster_audit_records(); v=ros["starts"][0]; b=copy.deepcopy(rec)
    k=lambda r:r["node"]==v["task"] and r["start_seed"]==v["start_seed"]
    b["campaigns"]=[r for r in b["campaigns"] if not k(r)]; b["starts"]=[r for r in b["starts"] if not k(r)]
    P=[]
    try:
        o=VS.summarize_audits(b); P.append(("A no roster, one start absent:",o["status"],o.get("starts_total")))
    except Exception as exc:
        P.append(("A no roster refused:",type(exc).__name__,str(exc)))
    try:
        o=VS.summarize_audits(b,ros); P.append(("B roster, one start absent:",o["status"],"planning SD issued:",o["upper_planning_sd"]))
    except Exception as exc:
        P.append(("B refused:",type(exc).__name__,str(exc)))
    doc=C._manifest_doc("L",max_attempts=2); t=C._run(tmp_path,"c",doc); led=Path(t["campaign_dir"])/"a4_ledger.jsonl"
    P.append(("C",t["status"],"decide_calls",t["decide_calls"],"exposure",t["exposure"],"reconciled",t["spending_reconciled"],"spending",t["spending"],"job",t["job_id"]))
    P.append(("C ledger file",led.is_file() and hashlib.sha256(led.read_bytes()).hexdigest()[:12],"terminal prediction digest",t["prediction_ledger_sha256"][:12]))
    for x in ("something nobody foresaw","KeyError: 'mapping'","F and X action inputs not equal before step 2"): P.append(("D class of",x,"->",R.classify_stop_class(x)))
    pins,_=T._write_pins(tmp_path); p,_,_=PB.load_pins(pins); it=PB.build_plan(ros,p,repo_root=C.REPO)[0]; a4=PB._manifest_doc(it,p)["a4"] if "manifest" not in it else it["manifest"]["a4"]
    P.append(("E batch manifest has limits:", "limits" in a4, "guard enabled:", R.BudgetGuard(a4.get("limits"),1).enabled))
    base={"schema":R.TERMINAL_SCHEMA,"status":"INFRASTRUCTURE_STOP","retry_allowed":True,"manifest_sha256":"f"*64,"attempt":1,"stop_class":"digest_or_pin_drift","error":"x","job_id":"made-up","spending_reconciled":True}
    f=tmp_path/"p.json"; f.write_text(json.dumps(base)+"\n")
    try: R.check_retry_allowed(f,manifest_sha256="f"*64,attempt=2,max_attempts=2); P.append(("F retry after digest drift: admitted",))
    except R.RunnerError as e: P.append(("F refused",str(e)))
    f.write_text(json.dumps({**base,"stop_class":"cpu_admission_retry","remaining_budget":{},"operation_key":"k"})+"\n")
    try: R.check_retry_allowed(f,manifest_sha256="f"*64,attempt=2,max_attempts=2); P.append(("G CPU retry, exposure unknown, empty budget: admitted",))
    except R.RunnerError as e: P.append(("G refused",str(e)))
    with capsys.disabled():
        print(); [print(*x) for x in P]
