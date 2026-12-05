"""Generated E2 forks exercise the bound harness without live dispatch."""

import json
import os
from pathlib import Path

import pytest

from paperc import e2_fork as fork
from paperc import e2_fork_run as runner

PAPER = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def manifest():
    return runner.load_manifest(PAPER)


def test_manifest_and_collisions(manifest, monkeypatch):
    assert [root["instance_seed"] for root in manifest["roots"]] == list(fork.ROOTS)
    assert len({seed for root in manifest["roots"] for rep in root["replicates"]
                for seed in rep["audit_joint_seeds"]}) == 24 * 2 * 10
    base, extension = [(PAPER / path).read_bytes() for path in (runner.base.REGISTRY, runner.base.REGISTRY_EXTENSION)]
    monkeypatch.setattr(fork, "WORKER", range(58_000, 58_048))
    with pytest.raises(ValueError, match="registered"):
        fork.manifest(base, extension)


def test_selection_replays_exact_propensity_and_shortfall(monkeypatch):
    monkeypatch.setattr(fork.aa, "DRAW_NUMPY", fork.aa.np.__version__)
    eligible = dict.fromkeys(fork.ROOTS, ())
    empty = fork.selection(eligible, "seal")
    assert empty["shortfall"] == 24 and not empty["points"]
    eligible[54_072] = (1, 20, 80)
    eligible[54_073] = (20,)
    picked = fork.selection(eligible, "seal")
    assert picked == fork.selection(dict(reversed(list(eligible.items()))), "seal")
    assert picked["shortfall"] == 22
    assert [row["p_select"] for row in picked["points"]] == [[1, 3], [1, 1]]
    assert picked["points"][1]["trial"] == 20
    del eligible[54_082]
    with pytest.raises(ValueError, match="every fixed reference"):
        fork.selection(eligible, "seal")


def test_join_refuses_missing_foreign_or_reweighted_rows(manifest):
    root = manifest["roots"][0]
    point = {"seed": root["instance_seed"], "trial": 1, "p_select": [1, 2]}
    rows = [{**point, "snapshot_sha256": "snapshot", "repetition": rep["repetition"],
             "audit_seeds": rep["audit_joint_seeds"], "role": role, "scores": [value] * 10}
            for rep in root["replicates"] for role, value in zip(fork.AUDIT_ROLES, (0.8, 0.6, 0.7, 0.6))]
    values = fork.paired_rows(rows, point, "snapshot", root)
    assert [item["d"] for item in values] == pytest.approx([0.1, 0.1])
    for altered in ([*rows[:-1], rows[0]], rows[1:],
                    [{**rows[0], "p_select": [1, 1]}, *rows[1:]],
                    [{**rows[0], "audit_seeds": list(reversed(rows[0]["audit_seeds"]))}, *rows[1:]]):
        with pytest.raises(ValueError, match="audit join"):
            fork.paired_rows(altered, point, "snapshot", root)


def test_cohort_freezes_roster_and_preserves_partial_stop(tmp_path, monkeypatch, manifest):
    # Simulate the pinned runtime without changing the manifest's NumPy field.
    monkeypatch.setattr(fork.aa.np, "__version__", fork.aa.DRAW_NUMPY)
    root = manifest["roots"][0]["instance_seed"]
    dispatch_order = []

    class Window:
        def ready(self):
            return {"route_generation": 0}

    def reference(paper, spec, info, source, node, out, scratch, *, window, journal):
        out.mkdir()
        journal.reserve(info["campaign_id"], "start_runs")
        dispatch_order.append(info["instance_seed"])
        return (20,) if info["instance_seed"] == root else ()

    def bad_pair(paper, spec, info, point, reference, source, out, scratch, *, window, journal):
        assert dispatch_order == list(fork.ROOTS)
        assert reference.parent.name == "sealed_reference"
        journal.reserve(info["campaign_id"], "manager_calls")
        raise ValueError("unmatched peer fixture")

    monkeypatch.setattr(runner.aa_run, "reference", reference)
    monkeypatch.setattr(runner, "run_pair", bad_pair)
    spec = {"manifest_sha256": fork.aa.sha(fork.pilot.canonical(manifest)), "limits": fork.LIMITS}
    out, scratch, target = [tmp_path / name for name in ("live", "scratch", "sealed")]
    with pytest.raises(ValueError, match="unmatched peer"):
        runner.execute_cohort(PAPER, spec, None, None, out, scratch, target,
                              window=Window(), authority="fixture")
    runner.aa_run.verify_seal(target)
    assert not (target / "paired_readout.json").exists()
    summary = json.loads((target / "stage_summary.json").read_bytes())
    assert summary["status"] == "STOP" and summary["pooled_contrasts_suspended"]
    assert summary["aggregate"] == {"manager_calls": 1, "cpu_executions": 24}
    assert summary["selected"][0]["trial"] == 20
    with pytest.raises(ValueError, match="new, canonical"):
        runner.execute_cohort(PAPER, spec, None, None, out, scratch, target,
                              window=Window(), authority="fixture")


def test_real_harness_arms_revision_and_manager_cap(tmp_path, monkeypatch, manifest):
    from r1.harness import harness_commit, harness_root, import_harness

    if not os.environ.get("AR_HARNESS_ROOT") or harness_commit(harness_root())["commit"] != runner.base.HARNESS:
        pytest.skip("set AR_HARNESS_ROOT to the bound harness")
    harness = import_harness()
    from autoresearch.control_plane import campaign
    from autoresearch.manager.base import ManagerProposal
    from autoresearch.nodes.registry import load_registered_node
    from autoresearch.worker.base import WorkerResult
    from r1.c3.features import apply_edit

    root = manifest["roots"][0]
    source = harness / "nodes" / fork.pilot.NODE
    node = load_registered_node(fork.pilot.NODE, repo_root=harness)
    spec = {"starting_config_sha256": fork.aa.sha(fork.pilot.canonical({"train.py": (source / "train.py").read_text()})),
            "proposer": {"model": "fixture", "temperature": .2, "proposal_schema": "manager_proposal/v1",
                         "gguf_sha256": "fixture"}, "expected_worker": {}}
    traces = []

    class Manager:
        schema_version = "manager_proposal/v1"

        def __init__(self, rep):
            self.rep = rep

        def propose_next_trial(self, status, memory, node_spec, *, revision_feedback=None, revision_attempt=None):
            index, revision = status.budget_index, revision_attempt or 0
            key = fork.pilot.d26(root["campaign_id"], index, revision, self.rep)
            traces.append((index, revision, status.current_best_metric))
            symbol = "ALPHA" if self.rep else "HIDDEN_UNITS"
            edit = {"type": "python_constant", "symbol": symbol, "path": "train.py",
                    "old": status.current_constants[symbol], "new": str(32 + index)}
            return ManagerProposal(manager_mode="fixture", proposal_summary=f"candidate {index}",
                proposal_rationale="", target_files=("train.py",), objective="fixture",
                extra={"structured_edit": edit, "llm_call": {"parse_ok": True, "cache_prompt": False, "seed": key}})

    class Worker:
        mode = "fixture"

        def __init__(self, *, node_root, artifact_dir, timeout_seconds, train_seed, split_seed):
            self._node_root = node_root
            self._train_seed = train_seed
            self._split_seed = split_seed

        def run_trial(self, proposal, node, trial):
            train = self._node_root / "train.py"
            train.write_text(apply_edit({"train.py": train.read_text()}, proposal.extra["structured_edit"])["train.py"])
            return WorkerResult(worker_mode=self.mode, changed_files=("train.py",), success=True,
                parsed_metrics={"val_score": .49 if trial == 1 else .5 + trial * .003}, raw_log_ref="",
                patch_ref="fixture", git_commit_before="", git_commit_after="")

    def measure(work, out, config, seeds, expected_worker, permit):
        for _ in seeds:
            permit()
        return [0.5] * len(seeds)

    def contents():
        return {"route_generation": 0, "route_state": "ready", "checked_monotonic_ns": runner.base.time.monotonic_ns()}

    monkeypatch.setattr("r1.headroom.e1b_collect.make_manager", lambda node, seed, rep, cfg: Manager(rep))
    monkeypatch.setattr("autoresearch.worker.local_worker.LocalWorker", Worker)
    monkeypatch.setattr(campaign, "resolve_active_keys", lambda *_: ("HIDDEN_UNITS",))
    monkeypatch.setattr(campaign, "inactive_key_in_proposal", lambda prop, *_:
                        "ALPHA" if prop.extra["structured_edit"]["symbol"] == "ALPHA" else None)
    monkeypatch.setattr(runner.base, "measure", measure)
    window = runner.base.RecoverableRoute(contents)
    ref = tmp_path / "reference"
    journal = runner.base.AttemptCharges(tmp_path / "reference.jsonl", fork.LIMITS["reference"])
    eligible = runner.aa_run.reference(PAPER, spec, root, source, node, ref, tmp_path / "ref-work",
                                       window=window, journal=journal)
    assert eligible == tuple(range(1, 21))
    assert journal.totals["manager_calls"] == 20 and journal.totals["cpu_executions"] == 21

    def pair_at(trial):
        point = {"seed": root["instance_seed"], "trial": trial, "p_select": [1, 20], "eligible_points": 20}
        charge = runner.base.AttemptCharges(tmp_path / f"fork-{trial}.jsonl", fork.LIMITS["fork"])
        pair = runner.run_pair(PAPER, spec, root, point, ref, source, tmp_path / f"pair-{trial}",
                               tmp_path / f"pair-work-{trial}", window=window, journal=charge)
        return pair, charge.totals

    pair, totals = pair_at(1)
    assert totals["manager_calls"] == 4 * (80 - 1)
    for rep in pair["pairs"]:
        assert not rep["zero_suffix"] and not rep["proposer_cursor_diverged"]
        keep, discard = [rep["branches"][action] for action in fork.ACTIONS]
        assert keep["terminal"] == discard["terminal"] == "manager_call_cap"
        assert keep["runs"] == discard["runs"] == 0
        assert [(trial, revision) for trial, revision, _ in keep["proposer_cursor"][:3]] == [(2, 0), (2, 1), (2, 2)]
    assert {best for index, _, best in traces[20:] if index == 2} == {0.49, 0.5}
    assert pair["reference_propensity"] == {"keep": 0, "discard": 1}
    ending, totals = pair_at(20)
    assert all(rep["zero_suffix"] for rep in ending["pairs"])
    assert totals["manager_calls"] == totals["candidate_runs"] == 0
    assert totals["audit_runs"] == 40


def test_disallowed_reservations_fail_before_recording(tmp_path):
    for phase in fork.LIMITS:
        journal = runner.base.AttemptCharges(tmp_path / phase, {"manager_calls_total": 1, "cpu_executions_total": 1})
        journal.reserve("generated", "manager_calls")
        journal.reserve("generated", "candidate_runs")
        for kind in ("manager_calls", "audit_runs"):
            with pytest.raises(runner.base.BudgetExhausted):
                journal.reserve("generated", kind)
        assert len(journal.path.read_bytes().splitlines()) == 2
    assert fork.TOTAL == {"manager_calls_total": 9600, "cpu_executions_total": 4344}


def test_launch_requires_published_exact_note_review_and_resource_receipt(monkeypatch, tmp_path):
    import subprocess

    spec = {"paper_commit": "code", "harness_commit": "harness", "manifest_sha256": "manifest",
            "pins": {"runner.py": fork.aa.sha(b"runner")}}
    raw = fork.pilot.canonical(spec)
    spec_sha = fork.aa.sha(raw)
    note = {"stage": runner.STAGE, "task": runner.TASK, "approved": "true", "signed_by": "fixture author",
            "attempt_id": runner.ATTEMPT, "paper_commit": "code", "harness_commit": "harness",
            "spec_path": runner.SPEC, "spec_sha256": spec_sha, "seed_manifest_sha256": "manifest",
            "manager_calls_total": "9600", "cpu_executions_total": "4344",
            "review_path": runner.REVIEW, "preflight_path": runner.PREFLIGHT}
    note_bytes = "".join(f"{key}: {value}\n" for key, value in note.items()).encode()
    review = f"Verdict: ACCEPTED\nCode-Commit: code\nSpec-SHA256: {spec_sha}\n".encode()
    preflight = review + (f"Attempt-ID: {runner.ATTEMPT}\nManager-Bound: 9600\nCPU-Bound: 4344\n"
                          "Dispatch: false\nPaper-B-Window: ACCEPTED\n").encode()
    hashes = [fork.aa.sha(data) for data in (note_bytes, review, preflight)]
    plan = ("## 10. Open decisions\n\n### 6 December 2026 (author)\n\n"
            "| ID | Decision |\n|---|---|\n"
            f"| {runner.PREPARATION} | Prepare (author, 5 Dec) |\n"
            f"| {runner.LAUNCH} | (author, 6 Dec) {' '.join(hashes)} {spec_sha} |\n")
    files = {runner.AUTHORIZATION: note_bytes, runner.SPEC: raw, runner.REVIEW: review,
             runner.PREFLIGHT: preflight, "docs/r1/PLAN.md": plan.encode(), "runner.py": b"runner"}

    def fake_git(paper, op, *args):
        if op == "merge-base":
            assert args == ("--is-ancestor", "code", "published")
            return b""
        assert op == "show" and args[0].startswith("published:")
        path = args[0].split(":", 1)[1]
        if path not in files:
            raise subprocess.CalledProcessError(1, ["git", op, *args])
        return files[path]

    monkeypatch.setattr(runner.base.audit, "_published_bytes_ref", lambda _: "published")
    monkeypatch.setattr(runner.base, "git", fake_git)
    assert runner.authorize(tmp_path, raw, spec) == hashes[0]
    files[runner.PREFLIGHT] = preflight.replace(b"Dispatch: false", b"Dispatch: true")
    with pytest.raises(ValueError, match="preflight"):
        runner.authorize(tmp_path, raw, spec)
    files[runner.PREFLIGHT] = preflight
    files[runner.AUTHORIZATION] = note_bytes.replace(b"approved: true", b"approved: false")
    with pytest.raises(ValueError, match="published launch note"):
        runner.authorize(tmp_path, raw, spec)
    files[runner.AUTHORIZATION] = note_bytes
    files["docs/r1/PLAN.md"] = plan.replace(hashes[2], "unbound").encode()
    with pytest.raises(ValueError, match="separately signed"):
        runner.authorize(tmp_path, raw, spec)
