"""add. 127 item 3: matched per-arm records of sends, workers and forecasts beside the decision comparison,
for every four-arm fixture scenario of add. 123/124 (fixture-out at 5d415d16d) and add. 127 r3."""
import glob
import json
import os
import sys

SRC = {"r2": "/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add124/fixture-out",
       "r3": "/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-add127/fixture-out"}
SKIP = {"r2_joint_token_time_bound", "r2_occupancy_events", "r2_occupancy_wire"}
ABBR = {"decisions_sha256": "dec", "failed_invalid": "fi", "n_keeps": "keeps", "audit_gains_sha256": "SCORE",
        "final_config_sha256": "cfg", "audit_status": "audit", "opportunities": "opp", "status": "status",
        "stop_class": "stop", "retry_allowed": "retry", "ended_on": "ended", "endpoint_status": "endpoint",
        "counts": "counts", "ran": "ran", "n_decisions": "ndec", "actions_sha256": "act", "n_actions": "nact",
        "sidecar_calls_attempted": "fc", "fallback_calls": "fb", "proposer_errors": "perr"}


def cell(a, changed):
    if not a.get("ran"):
        return "not run"
    c = a.get("counts") or {}
    st = a.get("status") or "?"
    if a.get("stop_class"):
        st += "/" + a["stop_class"]
    au = a.get("audit_status") or "no audit"
    ch = ",".join(ABBR.get(k, k) for k in changed) if changed else "="
    return (f"{st}; calls {c.get('manager_calls')}, runs {c.get('runs')} (fi {a.get('failed_invalid')}), "
            f"fc {c.get('forecasts')}/fb {a.get('fallback_calls')}; keeps {a.get('n_keeps')}; {au}; Δ {ch}")


rows = []
for tag, d in SRC.items():
    for f in sorted(glob.glob(d + "/*.json")):
        name = os.path.basename(f)[:-5]
        if name in SKIP or (tag == "r3" and not name.startswith("r3_")):
            continue
        j = json.load(open(f))
        if "fingerprint" in j:
            fp, cmp = j["fingerprint"], j.get("vs_base") or {}
            order = fp.get("order") or ["K", "P", "L", "X"]
            rows.append((name, "".join(order), fp.get("unit_status"), fp.get("budget_stop_reason") or "",
                         {arm: cell(fp["arms"][arm], (cmp.get(arm) or {}).get("decision_fields_changed"))
                          for arm in "KPLX"}))
        elif name.startswith("r3_order_hazard"):
            for o, v in j.items():
                recs = v["per_arm_records"]
                rows.append((f"{name}/{o}", "".join(v["arm_order"]), "interrupted", "",
                             {arm: "{}{}; calls {}, runs {} (fi {}), fc {}; {}; Δ {}".format(
                                 recs[arm]["status"], "/" + recs[arm]["stop_class"] if recs[arm]["stop_class"] else "",
                                 recs[arm]["manager_calls"], recs[arm]["worker_runs_charged"], recs[arm]["failed_invalid"],
                                 recs[arm]["forecasts"], recs[arm]["audit_status"],
                                 ",".join(ABBR.get(k, k) for k in v["vs_base"][arm]["decision_fields_changed"]) or "=")
                              for arm in "KPLX"}))
        elif "per_arm_records" in j:
            recs = j["per_arm_records"]
            cmp = j.get("vs_base") or {}
            rows.append((name, "", j.get("unit_status") or "", j.get("recorded_stop_reason") or "",
                         {arm: ("not run" if not recs[arm]["ran"] else "{}; calls {}, runs {} (fi {}), keeps {}; {}{}".format(
                             recs[arm]["status"], recs[arm]["manager_calls"], recs[arm]["worker_runs_charged"],
                             recs[arm]["failed_invalid"], recs[arm]["n_keeps"], recs[arm]["audit_status"] or "no audit",
                             ("; Δ " + (",".join(ABBR.get(k, k) for k in cmp[arm]["decision_fields_changed"]) or "="))
                             if arm in cmp else "")) for arm in "KPLX"}))

out = ["| Scenario | Order | Unit | Recorded stop | K | P | L | X |", "|---|---|---|---|---|---|---|---|"]
for name, order, unit, stop, cells in rows:
    out.append(f"| `{name}` | {order} | {unit} | {stop.replace('budget_stop_', '')} | "
               + " | ".join(cells[a] for a in "KPLX") + " |")
sys.stdout.write("\n".join(out) + "\n")
