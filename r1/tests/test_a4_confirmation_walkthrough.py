"""Full synthetic §4A confirmation walkthrough (local/20261217-43).

Roster N=112 -> pins -> manifests -> F, X and L scripted campaigns -> pair check
-> audit plan -> scripted audit with one missing audit -> frozen confirmation
analysis -> the three exports.  Faults are injected in L and in the F/X pairs:
rejected first proposal, unparseable proposal, controller stop, training failure,
one infrastructure retry and one missing audit.  No real root, result value,
model service, protected read or launch is used.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
from pathlib import Path

import pytest

from r1.c3 import a4_audit_plan as AP
from r1.c3 import a4_audit_runner as AR
from r1.c3 import a4_campaign_runner as R
from r1.c3 import a4_confirmation_analysis as CA
from r1.c3 import a4_confirmation_exports as EX
from r1.c3 import a4_confirmation_roster as CR
from r1.c3 import a4_exposure_map as EM
from r1.c3 import a4_live_binding as LB
from r1.c3 import a4_pilot_batch as PB
from r1.c3 import features
from r1.c3 import p3_split
from r1.c3.d3 import audit as G6
from r1.c3.d3_controllers import LadderController
from r1.c3.d3_sidecar import D3SidecarRuleController
from r1.c3.d3.snapshots import config_sha256
from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
from r1.headroom.scripted_manager import ScriptedRandomManager
from r1.tests import test_a4_campaign_runner as CT
from r1.tests import test_a4_confirmation_three_arms as TA
from r1.tests import test_a4_v40_independent as TI
from r1.tests.c3_campaign_fixtures import HARNESS
from autoresearch.control_plane.controller import ControlDecision
from r1.scripts.c3_env_replay import tree_digest

PLAN_TEXT = (
    "## 10. Open decisions\n\n"
    "### 17 December 2026 — synthetic confirmation walkthrough\n\n"
    "| ID | Decision |\n"
    "|---|---|\n"
    "| R1-B-4A-CONFIRMATION | Synthetic test row; no authority. |\n"
)
CONT = [0.0] * 10 + [0.5, 0.5]
SKIP = [0.99] + [0.01 / 11.0] * 11


class WalkthroughWorker:
    """Deterministic config-metric worker for python and yaml nodes (no model)."""
    mode = "walkthrough_scripted_worker"
    deterministic = True

    def __init__(self, node_root, *, fail_trial=None):
        self.node_root = Path(node_root)
        self.fail_trial = fail_trial
        self.runs = 0

    def run_trial(self, proposal, node_spec, budget_index):
        return self._run(proposal, node_spec, budget_index, budget_index)

    def run_trial_at_seed(self, proposal, node_spec, budget_index, *, train_seed, split_seed=None):
        return self._run(proposal, node_spec, budget_index, train_seed)

    def _run(self, proposal, node_spec, budget_index, seed):
        from autoresearch.worker.base import WorkerResult
        self.runs += 1
        if self.fail_trial is not None and int(budget_index) == int(self.fail_trial):
            return WorkerResult(
                worker_mode=self.mode, changed_files=(), success=False, parsed_metrics={},
                raw_log_ref="fake.log", patch_ref="", git_commit_before="b",
                git_commit_after="b", failure_message="scripted training failure",
                extra={"failure_category": "runtime_error"})
        edit = (proposal.extra or {}).get("structured_edit")
        changed = ()
        if isinstance(edit, dict):
            path = str(edit.get("path"))
            target = self.node_root / path
            text = target.read_text(encoding="utf-8")
            files = features.apply_edit({path: text}, edit)
            target.write_text(files[path], encoding="utf-8")
            changed = (path,)
        metric = 0.5 if int(budget_index) < 2 else 0.55
        return WorkerResult(
            worker_mode=self.mode, changed_files=changed, success=True,
            parsed_metrics={node_spec.metric_name: float(metric)},
            raw_log_ref="fake.log", patch_ref="fake.diff",
            git_commit_before="b", git_commit_after="a")


def test_full_three_arm_walkthrough_exports_and_analysis(tmp_path, monkeypatch):
    roster = CR.build_confirmation_roster(112)
    fault_start = roster["starts"][0]
    switch_start = roster["starts"][1]
    verify_start = roster["starts"][2]
    reverse_start = roster["starts"][3]
    targets = {
        "fault": fault_start["campaign_id"],
        "switch": switch_start["campaign_id"],
        "verify": verify_start["campaign_id"],
        "reverse": reverse_start["campaign_id"],
    }
    active = {"cid": None}
    by_cid = {s["campaign_id"]: s for s in roster["starts"]}
    pin = Pin.load(write_fake_pin(tmp_path / "pin"))
    sidecar = Sidecar(pin, FakeLoader({"default": CT.RAW}))
    url = sidecar.start()
    try:
        pins_path, pins = TA._write_pins(tmp_path, sidecar=(pin, url), roster=roster)
        pins["limits"].update({
            "pair_hours_first": 1000.0, "pair_hours_retry": 100.0,
            "manager_requests_first": 50000, "manager_requests_retry": 5000,
            "charged_runs_first": 10000, "charged_runs_retry": 1000,
            "bounded_pair_hours_per_campaign": 50.0, "max_attempts": 2,
            "audit_fits": 5000, "audit_cpu_hours": 100.0,
        })
        pins["admissible_campaign_ids"] = [
            f"{s['campaign_id']}:{arm}" for s in roster["starts"] for arm in s["arm_order"]]
        ltmpl = pins["d3_templates"]["L"]
        ltmpl["data_cache_root"] = pins["d3"]["data_cache_root"]
        ltmpl["route"] = dict(ltmpl["route"])
        ltmpl["route"]["environment"] = dict(pins["d3"]["route"]["environment"])
        pins_path.write_text(json.dumps(pins, indent=1, sort_keys=True) + "\n")
        monkeypatch.setattr(PB, "verify_checkout", lambda root, commit: None)
        monkeypatch.setattr(PB, "verify_harness", lambda root, commit: None)
        monkeypatch.setattr(PB, "verify_runtime_digests",
                            lambda p, **kw: {"proposer": {"pid": 1}, "sidecar_digest": "a" * 64})
        monkeypatch.setattr(PB, "wait_for_memory",
                            lambda p, **kw: {"proposer_free_mib": 25000.0,
                                             "sidecar_free_mib": 15000.0, "waits": 0})
        monkeypatch.setattr(R, "SEARCH_RUN_LIMIT_S", 600.0)

        original_make_x = LB.make_x_arm

        def fake_make_f(ctx, tokenizers, sidecar_prior, **kw):
            prior = LB.SuppliedVectorPrior(
                lambda view, row: {"vector": list(CONT)}, arm="F",
                version="F/scripted/v1", digest="f" * 64)
            controller = D3SidecarRuleController(
                prior, ctx, tokenizers=tokenizers, fallback=kw.get("fallback"),
                sigma_cmp=kw.get("sigma_cmp"), verify_runs=kw.get("verify_runs"),
                split_policy=kw.get("split_policy"), on_progress=kw.get("on_progress"))
            return LB.LiveA4Arm(
                "F", controller, ledger_path=kw["ledger_path"], start_id=kw["start_id"],
                prior=prior, shadow_x=lambda view, row: {"vector": [1.0 / 12] * 12},
                model_pin=kw.get("model_pin") or {"arm": "F"},
                calibration_pin=kw.get("calibration_pin") or {
                    "temperature_applied": False, "bin0": "as_served",
                    "sidecar_released_unchanged": True},
                shadow_log_path=kw.get("shadow_log_path"))

        def fake_make_x(ctx, tokenizers, supply=None, **kw):
            sid = str(kw.get("start_id"))
            start = by_cid.get(sid)
            per_task_j = (int(start["order"]) % 16) if start is not None else -1
            # F and X differ on the dedicated switch start, the reverse start (X runs),
            # and two starts per task (X skips after trial 1) so F-X differences vary by task.
            vec = SKIP if (sid == targets["switch"] or per_task_j in (5, 9)) else CONT
            return original_make_x(ctx, tokenizers,
                                   lambda view, row, vec=vec: {"vector": list(vec)}, **kw)

        # Reverse switch start needs F=SKIP and X=CONT; F is built in fake_make_f.
        original_make_f = LB.make_f_arm

        def fake_make_f_dispatch(ctx, tokenizers, sidecar_prior, **kw):
            if str(kw.get("start_id")) == targets["reverse"]:
                prior = LB.SuppliedVectorPrior(
                    lambda view, row: {"vector": list(SKIP)}, arm="F",
                    version="F/scripted/v1", digest="f" * 64)
                controller = D3SidecarRuleController(
                    prior, ctx, tokenizers=tokenizers, fallback=kw.get("fallback"),
                    sigma_cmp=kw.get("sigma_cmp"), verify_runs=kw.get("verify_runs"),
                    split_policy=kw.get("split_policy"), on_progress=kw.get("on_progress"))
                return LB.LiveA4Arm(
                    "F", controller, ledger_path=kw["ledger_path"], start_id=kw["start_id"],
                    prior=prior, shadow_x=lambda view, row: {"vector": [1.0 / 12] * 12},
                    model_pin=kw.get("model_pin") or {"arm": "F"},
                    calibration_pin=kw.get("calibration_pin") or {
                        "temperature_applied": False, "bin0": "as_served",
                        "sidecar_released_unchanged": True},
                    shadow_log_path=kw.get("shadow_log_path"))
            return fake_make_f(ctx, tokenizers, sidecar_prior, **kw)

        monkeypatch.setattr(LB, "make_f_arm", fake_make_f_dispatch)
        monkeypatch.setattr(LB, "make_x_arm", fake_make_x)

        orig_ds = D3SidecarRuleController.decide
        orig_lad = LadderController.decide

        def ds_decide(self, view, mask):
            cid = active["cid"]
            if cid == targets["fault"] and view.epoch == "E0" and int(view.budget_index) == 4:
                return ControlDecision("stop", {}, self.version, view.input_hash(), detail={})
            if cid == targets["verify"] and view.epoch == "E2" and \
                    int(view.budget_index) == 2 and mask.get("verify"):
                return ControlDecision("verify", {}, self.version, view.input_hash(), detail={})
            return orig_ds(self, view, mask)

        def lad_decide(self, view, mask):
            if active["cid"] == targets["fault"] and view.epoch == "E0" and \
                    int(view.budget_index) == 4:
                return ControlDecision("stop", {}, self.version, view.input_hash(), detail={})
            return orig_lad(self, view, mask)

        monkeypatch.setattr(D3SidecarRuleController, "decide", ds_decide)
        monkeypatch.setattr(LadderController, "decide", lad_decide)

        class TelemetryManager:
            mode = "scripted_telemetry"
            deterministic = False

            def __init__(self, task, s, r, *, fail_first=False, fault=False):
                self.inner = ScriptedRandomManager(task, seed=s, repetition=r,
                                                   categorical_prob=0.0)
                self.s, self.r = int(s), int(r)
                self.fail_first, self.fault, self.done = fail_first, fault, False

            def propose_next_trial(self, status, memory_context, node_spec, *,
                                   revision_feedback=None, revision_attempt=None):
                trial = int(status.budget_index)
                if self.fail_first and not self.done:
                    self.done = True
                    exc = ConnectionError("simulated proposer loss")
                    exc.llm_call_attempts = [
                        {"attempt": 0, "error_class": "connection"},
                        {"attempt": 1, "error_class": "connection"}]
                    exc.llm_call_seed = 1000 * self.s + 10 * trial + int(revision_attempt or 0)
                    exc.llm_call_retry_policy = {
                        "version": "bounded_transport_retry/v1", "max_attempts": 3}
                    raise exc
                prop = self.inner.propose_next_trial(status, memory_context, node_spec)
                extra = {**prop.extra, "llm_call": {
                    "seed": 1000 * self.s + 10 * trial + int(revision_attempt or 0),
                    "latency_ms": 0.1,
                    "transport_attempts": [{"attempt": 1, "error_class": None}]}}
                if self.fault and trial == 1:
                    edit = dict(extra["structured_edit"])
                    edit["old"] = "99.0"
                    extra["structured_edit"] = edit
                elif self.fault and trial == 2:
                    extra["parse_failed"] = True
                    extra.pop("structured_edit", None)
                return dataclasses.replace(prop, extra=extra)

        def runner(manifest_path, attempt_dir, **kw):
            doc = json.loads(Path(manifest_path).read_text())
            a4 = doc["a4"]
            cid = a4["start"]["campaign_id"]
            arm = a4["arm"]
            task = a4["start"]["task"]
            attempt = kw.get("attempt")
            active["cid"] = cid
            fault = cid == targets["fault"]
            fail_first = cid == targets["verify"] and arm == "L" and attempt == 1
            kw.pop("harness", None)
            kw.pop("repo_root", None)
            try:
                return R.run_campaign_from_manifest(
                    manifest_path, attempt_dir,
                    worker_factory=lambda node, seed: WalkthroughWorker(
                        node, fail_trial=3 if fault else None),
                    manager_factory=lambda m, s, r: TelemetryManager(
                        task, s, r, fail_first=fail_first, fault=fault),
                    tokenizers=TA._tokenizers(), harness=HARNESS, apply_env=False, **kw)
            finally:
                active["cid"] = None

        roster_path = tmp_path / "roster.json"
        roster_path.write_text(json.dumps(roster, indent=1, sort_keys=True) + "\n")
        out = tmp_path / "batch"
        result = PB.run_batch(roster_path, pins_path, out, job_id="card43-walkthrough",
                              observed=TA._observed(pins["d3"]), campaign_runner=runner)
        assert result["status"] == "COMPLETE", (result["status"], result["stop_reason"])
        assert result["campaigns_total"] == 336 and result["campaigns_completed"] == 336
        assert result["attempts_run"] == 337  # one infrastructure retry
        assert len(result["pair_checks"]) == 112
        assert all(p["status"] == "pass" for p in result["pair_checks"])

        # Accepted attempts (highest attempt per campaign/arm) for the audit plan.
        accepted = {}
        for terminal_path in sorted((out / "attempts").rglob("terminal.json")):
            term = json.loads(terminal_path.read_text())
            key = (term["campaign_id"], term["arm"])
            if key not in accepted or term["attempt"] > accepted[key]["attempt"]:
                accepted[key] = term
        assert len(accepted) == 336
        plan = AP.build_pilot_audit_plan([Path(t["out_dir"]) for t in accepted.values()])
        plan_path = tmp_path / "audit_plan.json"
        plan_path.write_text(json.dumps(plan, indent=1, sort_keys=True) + "\n")
        plan_sha = hashlib.sha256(plan_path.read_bytes()).hexdigest()
        target_row = next(r for r in plan["campaigns"]
                          if r["campaign_id"] == targets["verify"] and r["arm"] == "L")
        target_digest = target_row["configs"][1]["config_sha256"]
        assert target_row["configs"][0]["config_sha256"] != target_digest

        def fake_audit_runner(node, files, seeds):
            digest = config_sha256(files)
            if digest == target_digest:
                raise G6.AuditFitFailed("planted missing audit")
            base = 1.0 + int(digest[:4], 16) / 65536.0
            return [G6.Run(seed=int(s), metric=base + 0.001 * int(s),
                           run_sha256=hashlib.sha256(f"{digest}:{s}".encode()).hexdigest())
                    for s in seeds]

        audit_out = tmp_path / "audit"
        records = AR.run_audit_plan(
            str(plan_path), audit_out, plan_sha256=plan_sha,
            sigma_by_task=AR.sigma_from_constants(
                json.loads(Path("docs/r1/reports/d3_g2_20261127/d3_constants.json").read_text()),
                list(CA.TASKS)),
            runner=fake_audit_runner,
            audit_worker=pins["audit_worker"],
            route_environment=pins["d3"]["route"]["environment"],
            audit_data_caches=pins["audit_data_caches"],
            audit_thread_vars=pins["audit_thread_vars"])
        assert records["status"] == "INCOMPLETE"
        assert len(records["starts"]) == 112 and len(records["campaigns"]) == 336
        failed_audits = [f for f in records["failures"] if f["scope"] == "campaign"]
        assert failed_audits
        assert all(f["arm"] == "L" for f in failed_audits)
        assert any(f["campaign_id"] == targets["verify"] and f["arm"] == "L"
                   for f in failed_audits)

        # Frozen confirmation analysis on the audit records (one missing L audit).
        constants_path = Path("docs/r1/reports/d3_g2_20261127/d3_constants.json")
        constants = json.loads(constants_path.read_text())
        constants_sha = hashlib.sha256(constants_path.read_bytes()).hexdigest()
        pins_for_analysis = {"d3": {
            "constants": {"path": str(constants_path), "sha256": constants_sha},
            "nodes": list(CA.TASKS)}}
        audits_path = audit_out / "audit_records.json"
        audits = json.loads(audits_path.read_text())
        audits_sha = hashlib.sha256(audits_path.read_bytes()).hexdigest()
        config = {
            "schema": CA.CONFIG_SCHEMA, "bootstrap_seed": 20261216,
            "bootstrap_replicates": 10, "practical_margin": 0.20,
            "metric_bounds": {t: [0.0, 1.0] for t in CA.TASKS},
            "metric_bounds_source": "synthetic walkthrough",
        }
        analysis = CA.run_confirmation_analysis(
            audits, roster, config, plan_text=PLAN_TEXT, plan=plan, plan_sha256=plan_sha,
            audit_records_sha256=audits_sha,
            audit_sums={"audit_records.json": audits_sha}, constants=constants,
            constants_sha256=constants_sha, pins=pins_for_analysis)
        assert analysis["status"] == "OK_PRIMARY_SECONDARY_MISSING"
        assert analysis["missingness"]["primary_missing_arms"] == 0
        assert analysis["missingness"]["secondary_missing_arms"] >= 1
        assert analysis["confirmatory_verdict"] != "WITHHELD"

        # The three exports (and the opportunity extractor) on the same accepted attempts.
        accounting = EX.accounting_summary(roster, [out], plan_text=PLAN_TEXT)
        totals = accounting["totals"]
        assert totals["starts"] == 336 and totals["present"] == 336
        assert totals["failures"] == 0
        assert totals["early_ends"] == 3  # fault start: all three arms stopped at E0 trial 4
        assert totals["cap_ends"] == 16   # switch/reverse skip arms plus two starts per task
        assert totals["complete"] == 317
        assert totals["invalid_proposals"] == 3 and totals["unparseable_proposals"] == 3
        assert totals["training_failures"] == 3
        assert totals["verify_runs"] == 8  # F and X verify at E2 trial 2 (r=2 each)
        assert totals["worker_runs"] == totals["executed_runs"] + totals["verify_runs"]
        assert totals["unused_budget"] == 20 * totals["present"] - totals["worker_runs"]
        assert accounting["failed_attempts"]["totals"]["attempts"] == 1
        assert accounting["failed_attempts"]["totals"]["worker_runs"] == 0
        assert accounting["failed_attempts"]["totals"]["manager_requests"] == 2
        assert accounting["failed_attempts"]["rows"][0]["arm"] == "L"
        assert accounting["failed_attempts"]["rows"][0]["status"] == "INFRASTRUCTURE_STOP"

        switches = EX.switch_summary(roster, [out], plan_text=PLAN_TEXT)
        overall = switches["overall"]
        assert overall["roster_starts"] == 112 and overall["denominator"] == 112
        assert overall["incomplete_starts"] == 0 and overall["unpaired_starts"] == 0
        assert overall["denominator"] + overall["incomplete_starts"] + overall["unpaired_starts"] == 112
        assert overall["agree_throughout"] == 96
        assert overall["first_difference"]["F_runs_X_skips"] == 15
        assert overall["first_difference"]["F_skips_X_runs"] == 1
        assert all(overall["first_difference"][d] == 0 for d in (
            "F_keeps_X_discards", "F_discards_X_keeps", "other_action_difference",
            "other_decision_difference"))
        assert overall["later_differences"] > 0
        assert overall["starts_with_later_differences"] >= 2

        opportunities = EX.extract_opportunities(roster, [out], arms=("F", "X"),
                                                 plan_text=PLAN_TEXT)
        fx_trials = sum(
            sum(1 for row in rec["ledger"]) for rec in
            EX._load_accepted([out], roster)["accepted"].values()
            if rec["arm"] in ("F", "X"))
        assert len(opportunities) == fx_trials
        row0 = next(r for r in opportunities if r["node"] == "digits_mlp")
        insts = p3_split.load(p3_split.V2_PATH)["t0"]["nodes"][row0["node"]]["train"]
        ipath = tmp_path / "walk-inputs.jsonl"
        raw = (json.dumps({"proposal_id": "walk:t", "instance": insts[0],
                           "node": row0["node"], "prompt": row0["prompt"]},
                          sort_keys=True, separators=(",", ":")) + "\n").encode()
        ipath.write_bytes(raw)
        map_doc = EM.build_map([("walk_train", str(ipath), hashlib.sha256(raw).hexdigest())])
        exposure = EX.exposure_summary(roster, [out], map_doc=map_doc, arms=None,
                                       plan_text=PLAN_TEXT)
        assert exposure["reconciliation"]["offers"] == totals["trials"]
        assert exposure["reconciliation"]["a4_exposure_map_classify_checked"] is True
        assert sum(sum(c["offers"] for c in exposure["totals"][arm].values())
                   for arm in exposure["arms"]) == totals["trials"]
        assert sum(sum(c["runs"] for c in exposure["totals"][arm].values())
                   for arm in exposure["arms"]) == totals["executed_runs"]
        assert any(exposure["totals"][arm][cls]["offers"] > 0
                   for arm in exposure["arms"] for cls in EM.CLASSES)
        exact_total = sum(exposure["totals"][arm]["exact"]["offers"]
                          for arm in exposure["arms"])
        assert exact_total >= 1

        # The extractor output feeds the frozen a4_exposure_map classify CLI.
        opp_path = tmp_path / "opportunities.jsonl"
        map_path = tmp_path / "map.json"
        map_raw = json.dumps(map_doc, indent=1, sort_keys=True).encode() + b"\n"
        map_path.write_bytes(map_raw)
        opp_sha = EX._write_jsonl_exclusive(opp_path, opportunities)
        classified = tmp_path / "classified.json"
        rc = EM.main(["classify", "--map", str(map_path),
                      "--expected-map-sha256", hashlib.sha256(map_raw).hexdigest(),
                      "--opportunities", str(opp_path), "--expected-sha256", opp_sha,
                      "--out", str(classified)])
        assert rc == 0
        classified_doc = json.loads(classified.read_text())
        for arm in ("F", "X"):
            for cls in EM.CLASSES:
                assert classified_doc["arms"][arm]["totals"][cls] == \
                    exposure["totals"][arm][cls]["offers"]
    finally:
        try:
            sidecar.stop()
        except Exception:
            pass
