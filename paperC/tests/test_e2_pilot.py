"""Synthetic fixtures only. No nodes, model calls, runs, or evidence reads."""

import json
from pathlib import Path

import pytest

from paperc import e2_pilot as P
from paperc import e2_pilot_run as R

BASE = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def seed_registry():
    return P.extend_registry((BASE / R.REGISTRY).read_bytes(), (BASE / R.REGISTRY_EXTENSION).read_bytes())


def test_seed_manifest_and_collision(seed_registry):
    roster = P.manifest(seed_registry)
    assert len(roster["roots"]) == 60
    assert [r["instance_seed"] for r in roster["roots"]] == list(range(54_000, 54_060))
    assert roster["roots"][0]["audit_joint_seeds"] == list(range(10_500_000, 10_500_010))
    assert roster["roots"][-1]["audit_joint_seeds"] == list(range(10_559_000, 10_559_010))
    assert all(r["train_seed"] == r["split_seed"] == r["instance_seed"] for r in roster["roots"])
    bad = {**seed_registry, "paper_c_real_reservations": {**seed_registry["paper_c_real_reservations"],
           "collision": {"parent": "paperc_audits", "lo": 10_559_998, "hi": 10_560_001}}}
    with pytest.raises(ValueError, match="overlaps collision"):
        P.manifest(bad)


def fake_campaign(root):
    # Three invalid/disallowed rows followed by 19 more candidate runs.
    # A finite last-budget E2 remains eligible at zero runs remaining.
    campaign = root["campaign_id"]
    rows, events = [], []
    incumbent = .5
    policy = {"mu": 0, "tau": P.SIGMA, "sigma_cmp": P.SIGMA, "version": "fixture", "sha256": "fixture"}
    for i in range(1, 23):
        trial_id = f"{campaign}-trial-{i:03d}"

        def event(kind, **payload):
            events.append({"campaign_id": campaign, "trial_id": trial_id, "event_type": kind, "payload": payload})

        parse_ok = i != 2
        event("llm_call", seed=root["proposer_seeds_by_trial_and_revision"][i-1][0],
              cache_prompt=False, parse_ok=parse_ok)
        precheck = i in (2, 3)
        candidate = .503 if i == 1 else incumbent
        choice = "kept" if i == 1 else "failed_invalid" if precheck else "discarded"
        row = {"campaign_id": campaign, "trial_id": trial_id, "budget_index": i,
               "current_best_before": incumbent, "worker_mode": "local_precheck" if precheck else "local",
               "decision": choice, "failure_category": "bad_edit" if precheck else None,
               "parsed_metrics": {} if precheck else {"val_score": candidate}, "extra": {}}
        if not precheck:
            event("edit_novelty", config_equals_incumbent=i == 4, active_config_equals_incumbent=i in (4, 5),
                  effective_config_sha256="fixture")
            event("control_decision", epoch="E2", action="continue", llm_calls=0, mask={"continue": True})
            row["extra"]["keep_rule"] = {"applied": True, "delta_hat": candidate - incumbent,
                "version": "bayes_threshold/v1", "prior": {"mu": 0, "tau": P.SIGMA, "sigma": P.SIGMA,
                                                              "source": "fixture"}}
        rows.append(row)
        if choice == "kept":
            incumbent = candidate
    events.append({"campaign_id": campaign, "trial_id": None, "event_type": "campaign_completed",
                   "payload": {"records_written": len(rows)}})
    return rows, events, policy


def test_extract_guarded_first_last_run_and_exclusions(seed_registry):
    root = P.manifest(seed_registry)["roots"][0]
    rows, events, policy = fake_campaign(root)
    observed, counts = P.extract(rows, events, .5, policy, root)
    assert observed[0]["decision"] == "kept"
    assert observed[0]["m_hat"] == pytest.approx(.0015)
    assert [r["exclusion"] for r in observed[1:5]] == [
        "proposal_parse_failure", "precondition:bad_edit", "incumbent_repeat", "effective_noop"]
    assert observed[-1]["exclusion"] is None
    assert observed[-1]["candidate_runs_remaining"] == 0
    assert counts == {"candidate_runs": 20, "manager_calls": 22, "end": "candidate_run_cap"}


def test_extract_refuses_mismatched_policy_or_seed(seed_registry):
    root = P.manifest(seed_registry)["roots"][0]
    rows, events, policy = fake_campaign(root)
    rows[0]["extra"]["keep_rule"]["delta_hat"] = 0
    with pytest.raises(ValueError, match="pinned E2 posterior"):
        P.extract(rows, events, .5, policy, root)
    events[0]["payload"]["seed"] = -1
    with pytest.raises(ValueError, match="D26"):
        P.extract(rows, events, .5, policy, root)


def root_fixture(seed, m=0.0, kept=False, empty=False, audit=True):
    return {"node": P.NODE, "seed": seed, "start_config": "fixed", "sigma_d": P.SIGMA,
            "trials": [] if empty else [{"trial": 1, "m_hat": m, "decision": "kept" if kept else "discarded",
                                         "candidate_runs_remaining": 19, "exclusion": None}],
            "kept": [{"trial": 1, "delta_audit": P.SIGMA, "k": P.K}] if kept and audit else [],
            "charges": {"end": "candidate_run_cap"}}


def test_relevance_decisions_and_cluster_stakes():
    roster = list(P.ROOTS)
    roots = [root_fixture(s, kept=(s == roster[0])) for s in roster[:-1]] + [root_fixture(roster[-1], empty=True)]
    summary = P.summarize(roots)
    assert summary["disposition"] == "relevance pass"
    assert summary["bands"]["n_eligible"] == 59
    assert summary["bands"]["counts"]["0.5"] == 59
    assert summary["zero_eligible_roots"] == 1
    assert summary["stakes"]["roots_in_frame"] == 60
    assert summary["stakes"]["interval"] is None
    assert 0 < summary["stakes"]["undefined_draws"] < 9999
    assert summary["stakes"]["median"] == 1
    assert P.summarize([root_fixture(s, m=2 * P.SIGMA) for s in roster])["disposition"] == "stop"


def test_incomplete_coverage_preserves_denominator_and_defers():
    roots = [root_fixture(s) for s in P.ROOTS]
    roots[0] = root_fixture(P.ROOTS[0], m=None)
    summary = P.summarize(roots)
    assert summary["disposition"] == "relevance unevaluated"
    assert summary["bands"]["n_eligible"] == 60
    assert summary["bands"]["counts"]["0.5"] == 59
    assert summary["bands"]["shares"]["0.5"] is None
    roots[0] = root_fixture(P.ROOTS[0], kept=True, audit=False)
    assert P.summarize(roots)["disposition"] == "relevance unevaluated"
    assert P.summarize(roots[1:])["root_coverage"] == [59, 60]


def test_seal_refuses_existing_destination_and_hashes_copy(tmp_path):
    out, target = tmp_path / "out", tmp_path / "seal"
    out.mkdir()
    (out / "STOP.json").write_text("{}")
    R.seal(out, target)
    assert json.loads((target / "SEAL_RECEIPT.json").read_bytes()) == {"sha256": {"STOP.json": R.digest(b"{}")}}
    with pytest.raises(FileExistsError):
        R.seal(out, target)
    with pytest.raises(ValueError, match="attempt identifier"):
        R.paths("../../")


@pytest.mark.parametrize("case", ["original", "reissue", "candidate_cap", "audit_cap", "call_cap", "lost_reply",
                                  "revoked_before_manager", "revoked_before_candidate"])
def test_pinned_harness_guarded_root(tmp_path, monkeypatch, seed_registry, case):
    """Drive the normal campaign entry with a scripted proposer and a fake CPU worker."""
    import os
    from r1.harness import harness_commit, harness_root, import_harness

    if not os.environ.get("AR_HARNESS_ROOT") or harness_commit(harness_root())["commit"] != R.HARNESS:
        pytest.skip("set AR_HARNESS_ROOT to the Paper C harness pin")
    harness = import_harness()
    from autoresearch.manager.base import ManagerProposal
    from autoresearch.nodes.registry import load_registered_node
    from autoresearch.worker import local_worker
    from autoresearch.worker.base import WorkerResult
    from r1.headroom import e1b_collect
    from r1.c3.features import apply_edit

    root = P.manifest(seed_registry)["roots"][0]
    source = harness / "nodes" / P.NODE
    spec = {"expected_worker": {}, "proposer": {"model": "fixture", "temperature": .2,
                                                "proposal_schema": "manager_proposal/v1"},
            "starting_config_sha256": R.digest(P.canonical({"train.py": (source / "train.py").read_text()}))}
    audit_calls = []
    worker_calls = []
    manager_calls = []

    class Scripted:
        schema_version = "manager_proposal/v1"

        def propose_next_trial(self, status, memory_context, node_spec, **kwargs):
            i = status.budget_index
            manager_calls.append(i)
            if case == "lost_reply":
                raise ConnectionResetError("synthetic transport loss")
            edit = {"type": "python_constant", "symbol": "HIDDEN_UNITS", "path": "train.py",
                    "old": str(31 + i), "new": str(32 + i)}
            return ManagerProposal(manager_mode="fixture", proposal_summary=f"candidate {i}",
                proposal_rationale="", target_files=("train.py",), objective="fixture",
                extra={"structured_edit": edit, "llm_call": {"parse_ok": True, "cache_prompt": False,
                    "seed": root["proposer_seeds_by_trial_and_revision"][i-1][0]}})

    class Worker:
        mode = "fixture"

        def __init__(self, *, node_root, **opts):
            self.node_root = node_root

        def run_trial(self, proposal, node, i):
            worker_calls.append(i)
            train = self.node_root / "train.py"
            train.write_text(apply_edit({"train.py": train.read_text()}, proposal.extra["structured_edit"])["train.py"])
            return WorkerResult(worker_mode=self.mode, changed_files=("train.py",), success=True,
                parsed_metrics={"val_score": .5 + i * .003}, raw_log_ref="", patch_ref="fixture",
                git_commit_before="", git_commit_after="")

    def measure(scratch, out, config, seeds, worker, window):
        for _ in seeds:
            window()
            audit_calls.append(len(seeds))
        return [.5 + (int(config["train.py"].split("HIDDEN_UNITS = ")[1].splitlines()[0]) - 32) * .003
                for _ in seeds]

    monkeypatch.setattr(e1b_collect, "make_manager", lambda *_: Scripted())
    monkeypatch.setattr(local_worker, "LocalWorker", Worker)
    monkeypatch.setattr(R.audit, "worker_runtime", lambda *_: {})
    monkeypatch.setattr(R, "measure", measure)
    opts = {}
    charges = None
    state = "ready"

    def read():
        return {"checked_monotonic_ns": R.time.monotonic_ns(), "route_generation": 0, "route_state": state}

    class FixtureCharges(R.AttemptCharges):
        def reserve(self, root, kind):
            nonlocal state
            super().reserve(root, kind)
            if (case, kind) in (("revoked_before_manager", "manager_calls"),
                                ("revoked_before_candidate", "candidate_runs")):
                state = "revoked"

    route = R.RecoverableRoute(read)
    window = lambda: None
    if case != "original":
        limits = {**R.REISSUE_CAPS}
        if case in ("candidate_cap", "audit_cap"):
            limits["cpu_executions_total"] = 1 if case == "candidate_cap" else 23
        if case == "call_cap":
            limits["manager_calls_total"] = 1
        charges = FixtureCharges(tmp_path / "charges.jsonl", limits)
        opts = {"route": route, "charges_log": charges}
        window = route.ready

    def execute():
        return R.run_root(BASE, load_registered_node(P.NODE, repo_root=harness), source, root, spec,
                          tmp_path / "out", tmp_path / "scratch", window, **opts)

    if case.startswith("revoked_before_"):
        with pytest.raises(R.WindowClosed, match="did not admit"):
            execute()
        assert len(manager_calls) == (1 if case == "revoked_before_candidate" else 0)
        assert not worker_calls
        assert charges.totals["manager_calls"] == 1
        assert charges.totals["candidate_runs"] == (1 if case == "revoked_before_candidate" else 0)
        return
    if case == "lost_reply":
        with pytest.raises(R.WindowClosed, match="transport failed after dispatch"):
            execute()
        assert len(manager_calls) == charges.totals["manager_calls"] == 1
        assert worker_calls == [] and charges.totals["cpu_executions"] == 1
        assert not (tmp_path / "out" / "ledger.jsonl").exists()
        return
    if case in ("candidate_cap", "audit_cap", "call_cap"):
        with pytest.raises(R.BudgetExhausted):
            execute()
        expected = {"candidate_cap": (1, 0, 1), "audit_cap": (20, 20, 3), "call_cap": (1, 1, 1)}
        assert (len(manager_calls), len(worker_calls), len(audit_calls)) == expected[case]
        assert charges.totals["cpu_executions"] == len(worker_calls) + len(audit_calls)
        assert not (tmp_path / "out" / "result.json").exists()
        return
    result = execute()
    assert result["trials"][0]["incumbent"] == .5
    assert result["trials"][0]["decision"] == "kept"
    assert result["trials"][19]["candidate_runs_remaining"] == 0
    assert result["charges"] == {"start_runs": 1, "candidate_runs": 20, "audit_runs": 210,
                                 "manager_calls": 20, "cpu_executions": 231, "end": "candidate_run_cap"}
    assert audit_calls == [1] + [10] * 210
    if charges is not None:
        assert charges.totals == {key: result["charges"][key] for key in charges.totals}
        assert not any(charges.reconcile([result])["outside_completed_roots"].values())
    assert len(result["kept"]) == 20


def test_stale_watcher_rejected(monkeypatch):
    from types import SimpleNamespace
    pid = 1234
    fields = ["S", *(["0"] * 18), "4321"]
    fake_stat = "1234 (Compute watcher name) " + " ".join(fields)

    def read_text(path):
        return "fixture-boot" if path.name == "boot_id" else fake_stat

    monkeypatch.setattr(Path, "read_text", read_text)
    monkeypatch.setattr(Path, "stat", lambda path: SimpleNamespace(st_uid=42))
    monkeypatch.setattr(R.os, "getuid", lambda: 42, raising=False)
    window = {"watcher_pid": pid, "watcher_start_ticks": 4321, "watcher_boot_id": "fixture-boot"}
    R.check_watcher(window)
    for wrong in ({"watcher_start_ticks": 123}, {"watcher_boot_id": "after-reboot"}, {"watcher_pid": 1}):
        with pytest.raises(R.WindowClosed):
            R.check_watcher({**window, **wrong})
    fields[0] = "Z"
    fake_stat = "1234 (Compute watcher name) " + " ".join(fields)
    with pytest.raises(R.WindowClosed):
        R.check_watcher(window)


def test_draft_preflight_cannot_execute(tmp_path, monkeypatch):
    from types import SimpleNamespace
    import sys

    home = tmp_path / "source"
    source = home / "nodes" / P.NODE
    source.mkdir(parents=True)
    (source / "train.py").write_text("fixture")
    receipt = tmp_path / "admission.json"
    receipt.write_text("{}")
    attempt_paths = [tmp_path / name for name in ("out", "scratch", "seal")]
    spec = {"harness_commit": R.HARNESS, "attempt_id": "unused", "expected_worker": {},
            "proposer": {"thinking": False, "model": "llamacpp/gemma4_31b", "proposal_schema": "manager_proposal/v1"},
            "starting_config_sha256": R.digest(P.canonical({"train.py": "fixture"})),
            "manifest_sha256": "fixture"}
    monkeypatch.setattr(R, "bind", lambda *args: (spec, "fixture", {}))

    def refuse(*args):
        raise ValueError("no published signature")

    monkeypatch.setattr(R, "authorize", refuse)
    monkeypatch.setattr(R, "paths", lambda _: attempt_paths)
    monkeypatch.setattr(R, "import_harness", lambda: home)
    monkeypatch.setattr(R, "harness_commit", lambda *args: {"commit": R.HARNESS, "dirty": False})
    monkeypatch.setattr(R, "git", lambda *args: b"")
    monkeypatch.setattr(R, "runtime_guard", lambda *args: {})
    monkeypatch.setattr(R.audit, "worker_runtime", lambda *args: {})
    monkeypatch.setitem(sys.modules, "autoresearch.nodes.registry", SimpleNamespace(load_registered_node=lambda *a, **k:
        SimpleNamespace(metric_name="val_score", metric_direction="maximize", editable_paths=["train.py"],
                        run_command="python3 train.py")))
    monkeypatch.setitem(sys.modules, "autoresearch.worker.seeds", SimpleNamespace(seed_environment=lambda *a: {}))
    monkeypatch.setattr(R, "run_root", lambda *args: pytest.fail("preflight executed a root"))
    assert R.run(tmp_path, b"{}", receipt, preflight=True)["code_commit"] == "fixture"
    assert all(not p.exists() for p in attempt_paths)
    with pytest.raises(ValueError, match="no published signature"):
        R.run(tmp_path, b"{}", receipt)
    assert all(not p.exists() for p in attempt_paths)
