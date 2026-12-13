"""Synthetic only. No campaign, endpoint, credential, evidence or assigned pilot seed."""
from dataclasses import dataclass, replace
import hashlib
from pathlib import Path
from types import SimpleNamespace

import pytest

from r1.c3 import budget_pilot as P
from r1.c3.budget_pilot_audit import audit_cell
from r1.c3.d3 import adapter as A, audit
from r1.tests.test_d3_adapter import load_manifest
from autoresearch.control_plane import campaign
from autoresearch.control_plane.controller import compute_mask, ControlDecision, ControlView
from autoresearch.manager import langgraph_manager


def registry():
    return dict(paper_c={f: hashlib.sha256((A.REPO / "paperC/seeds" / f).read_bytes()).hexdigest()
                         for f in P.REGISTRIES}, paper_b=[[1, 100]], pending=[], prior_d26=[9876], complete=True)


def starts():
    return [P.Start(n, 900_000_000 + i, P.digest(i)) for i, n in enumerate(n for n in P.TASKS for _ in range(8))]


def build(rows=None, reg=None):
    reg = reg or registry()
    return P.build_manifest(rows or starts(), 1234567890, reg, P.digest(reg))


@pytest.fixture(scope="module")
def roster():
    return build()


def test_roster_replay_and_privacy(roster):
    reg = registry()
    P.validate_manifest(roster, P.digest(roster), starts()[::-1], 1234567890, reg, P.digest(reg))
    assert len(roster["batches"]) == 7
    orders, slots, draws = set(), set(), set()
    for task, batch in zip(P.TASKS, roster["batches"]):
        assert len(batch) == 8
        for root in batch:
            cells = P.search_cells(root)
            orders.add(tuple(c.name for c in cells))
            slots.add(root["caps"]["5"]["slot"])
            assert {c.name for c in cells} == set(P.CELLS)
            assert all(c.start.node == task and not hasattr(c, "audits") for c in cells)
            assert len({c.key for c in cells}) == 4
            assert len({c.stream for c in cells}) == 2
            assert len({c.verify_base for c in cells}) == 2
            for c in cells:
                cap = root["caps"][str(c.W)]
                assert cap["manager"][79][2] == P.manager_seed(c.stream, 80, 0, 2)
                assert cap["pairs"][79] == list(c.verify_seeds(80))
            draws.update(root["audits"])
            for cap in root["caps"].values():
                for group in cap["manager"] + cap["pairs"]:
                    draws.update(group)
    assert len(draws) == 56 * (10 + 2 * 80 * 5)
    assert len(orders) > 1 and slots == {0, 1}
    with pytest.raises(P.PilotStop):
        P.validate_manifest(dict(roster, master=0), P.digest(roster), starts(), 1234567890, reg, P.digest(reg))


@pytest.mark.parametrize("bad", [6201, 6302, 6319, 6329, 6650, 6880, 20010, 20801, 54061, 10500000,
                                  9876, 900000001, True, 0.1])
def test_bad_namespaces(bad):
    rows = starts()
    rows[0] = replace(rows[0], instance=bad)
    with pytest.raises(P.PilotStop):
        build(rows)


def test_incomplete_or_drifted_registry():
    with pytest.raises(P.PilotStop):
        build(reg=dict(registry(), complete=False))
    reg = registry()
    reg["paper_c"][P.REGISTRIES[0]] = "0"*64
    with pytest.raises(P.PilotStop):
        build(reg=reg)


def cell(name):
    return P.SearchCell(P.Start("digits_mlp", 900000000, "a"*64), name, "b"*64, 300000000)


@pytest.mark.parametrize("name", P.CELLS)
def test_reset_prompt_and_controller(tmp_path, monkeypatch, name):
    c = cell(name)
    constants = A.load_constants(load_manifest())
    harness = Path(A.harness_root())
    spec = A.load_registered_node(c.start.node, repo_root=harness)
    ctx = A.node_context(c.start.node, harness / "nodes" / c.start.node, spec, constants)
    c = replace(c, start=replace(c.start, start_sha256=A.config_sha256(ctx.start_files)))
    if c.arm == "A5":
        with pytest.raises(A.AdapterStop, match="frozen"):
            P.reset_cell(c, tmp_path, constants)
        # Substitute a factory only for the unavailable frozen model. Exercise real F budget wiring.
        def synthetic(arm, context, constants, **kwargs):
            assert arm == "A5"
            return A.RuleController(A.build_prior("A2", context.node, constants), context,
                                    verify_runs=2, split_policy="vary")
        monkeypatch.setattr(A, "build_controller", synthetic)
        tmp_path = tmp_path / "synthetic"
        tmp_path.mkdir()
    args = P.reset_cell(c, tmp_path, constants)
    with pytest.raises(FileExistsError):
        P.reset_cell(c, tmp_path, constants)
    assert args["compute_budget"].max_worker_runs == args["controller"].ctx.runs_total == c.W
    assert args["compute_budget"].max_llm_calls == args["budget"] == 80
    assert args["verify_runs"] == 2 and args["verify_seed_base"] == c.verify_base
    assert args["worker"]._train_seed == args["worker"]._split_seed == c.start.instance
    if c.arm == "LADDER":
        assert args["controller"].rule_layer is False
        assert args["keep_prior"].threshold == constants.ladder[c.start.node]["eta"]
    else:
        assert args["controller"].g == pytest.approx(0.1 * ctx.sigma_node)
    status = A.ManagerStatus(c.key, 1, None, spec.metric_name, spec.metric_direction)
    memory = SimpleNamespace(context_text="")
    def prompt(self, status, memory, node_spec, **kwargs):
        return langgraph_manager._prepare_context(dict(status=status, memory_context=memory,
                                                        node_spec=node_spec))["context_text"]
    monkeypatch.setattr(A.LangGraphManager, "propose_next_trial", prompt)
    text = args["proposal_backend"].propose_next_trial(status, memory, spec)
    assert f"W = {c.W} worker runs" in text and "80 proposer calls" in text
    assert "Campaign budget:" not in spec.description


def trial(c, i, status="valid", revisions=0, **kwargs):
    if kwargs.get("kept"):
        kwargs.setdefault("kept_sha256", P.digest([c.key, i]))
    return P.Trial(tuple(P.manager_seed(c.stream, i, 0, r) for r in range(revisions+1)), status, **kwargs)


def test_last_keep_binds_terminal():
    c = cell("S5")
    rows = [trial(c, i, kept=i in (1, 4)) for i in range(1, 6)]
    assert P.reconcile(c, rows)["terminal"] == rows[3].kept_sha256
    for i, bad in [(0, None), (3, "bad"), (4, "a"*64)]:
        altered = rows.copy()
        altered[i] = replace(rows[i], kept_sha256=bad)
        with pytest.raises(P.PilotStop, match="keep digest"):
            P.reconcile(c, altered)


def test_charge_revisions_invalid_failures_and_duplicates():
    c = cell("F5")
    rows = [trial(c, 1, "invalid", 2), trial(c, 2, "skip"), trial(c, 3, "duplicate"),
            trial(c, 4, kept=True), trial(c, 5, requested=True), trial(c, 6, "failure"),
            trial(c, 7), trial(c, 8)]
    receipt = P.reconcile(c, rows)
    assert (receipt["llm_calls"], receipt["worker_runs"], receipt["failed"], receipt["unfunded"]) == (10, 5, 1, 1)
    with pytest.raises(P.PilotStop, match="first valid"):
        P.reconcile(c, rows[:3] + [trial(c, 4)])
    with pytest.raises(P.PilotStop, match="exhaustion"):
        P.reconcile(c, rows + [trial(c, 9)])
    with pytest.raises(P.PilotStop, match="unfunded"):
        P.reconcile(c, rows[:4] + [replace(rows[4], verification=(("candidate", 1, True),))])


@pytest.mark.parametrize("n", [39, 40])
def test_last_call_and_simultaneous_exhaustion(n):
    c = cell("S40")
    rows = [trial(c, i, "duplicate" if i > 80 - n else "invalid", kept=i == 81 - n) for i in range(1,81)]
    receipt = P.reconcile(c, rows)
    assert receipt["capped"] and receipt["filled"] == (n == 40)
    assert receipt["ended_on"] == ("worker_runs" if n == 40 else "llm_call_cap")
    with pytest.raises(P.PilotStop):
        P.reconcile(c, [trial(c, 1, "skip")])


def test_harness_four_charges_without_campaign():
    @dataclass
    class Record:
        decision: object = campaign.TrialDecision.KEPT
        failure_category: object = None
        decision_rationale: str = ""

    pairs = []
    def run(*args, train_seed, split_seed):
        assert train_seed == split_seed
        pairs.append(("candidate" if args[2] < 950000 else "incumbent", train_seed, len(pairs) != 0))
        return SimpleNamespace(success=pairs[-1][-1], parsed_metrics={"score": 1.0})
    c = cell("F40")
    spec = SimpleNamespace(metric_name="score", metric_direction="maximize", editable_paths=())
    _, result = campaign._run_verify(record=Record(), proposal=A.ManagerProposal("synthetic", "", "", (), ""),
                                    node_spec=spec, worker=SimpleNamespace(run_trial_at_seed=run),
                                    incumbent_snapshot=None, base_budget_index=36, verify_runs=2,
                                    compute_budget=campaign.ComputeBudget(max_worker_runs=40, worker_runs=36),
                                    verify_split_policy="vary", verify_seed_base=c.verify_base)
    assert result["compute_budget"].worker_runs == 40
    rows = [trial(c, i, kept=i==1) for i in range(1,36)]
    receipt = P.reconcile(c, rows + [trial(c, 36, requested=True, verification=tuple(pairs))])
    assert receipt["verified"] == receipt["failed"] == 1 and receipt["worker_runs"] == 40
    with pytest.raises(P.PilotStop, match="mispaired"):
        P.reconcile(c, rows + [trial(c, 36, requested=True, verification=tuple(pairs[:-1]))])


@pytest.mark.parametrize("left", [3, 4])
def test_affordability(left):
    view = ControlView("E2", 2, (), 1., 1, None, SimpleNamespace(validity_status="valid", delta_vs_best=.1),
                       {"worker_runs_remaining": left}, None)
    mask = compute_mask(view, worker_runs_remaining=left, verify_runs=2)
    assert mask["verify"] == (left == 4)
    policy = SimpleNamespace(decide=lambda view, mask: ControlDecision("verify" if mask["verify"] else "continue"),
                             _verify_decision=lambda view, mask: ("verify", {}))
    decision = P.VerificationLog(policy).decide(view, mask)
    assert decision.action == ("verify" if left == 4 else "continue")
    assert decision.detail.get("unfunded_verify", False) == (left == 3)


def test_root_and_fresh_audit(roster):
    root = roster["batches"][0][0]
    files = {"train.py": "synthetic"}
    sha = A.config_sha256(files)
    root = dict(root, start=dict(root["start"], start_sha256=sha))
    receipts = []
    calls = []
    def runner(node, config, seeds):
        calls.append(seeds)
        return [audit.Run(s, 1., P.digest([s, len(calls)])) for s in seeds]
    for c in P.search_cells(root):
        rows = [trial(c, i, "invalid") for i in range(1,81)]
        metadata, private = audit_cell(c, files, files, sha, root["audits"], runner)
        assert private["start"] == private["terminal"]
        receipts.append(dict(trials=rows, counts=P.reconcile(c, rows), start=sha, terminal=sha, audit=metadata))
    assert len(calls) == 80 and len(P.check_root(root, receipts)) == 4
    for bad in (receipts[:-1], receipts[::-1], [receipts[1]]*4):
        with pytest.raises(P.PilotStop):
            P.check_root(root, bad)
    forged = P.digest("different endpoint")
    tampered = dict(receipts[0], terminal=forged,
                    audit=[dict(r, config=forged) if r["endpoint"] == "terminal" else r
                           for r in receipts[0]["audit"]])
    with pytest.raises(P.PilotStop, match="endpoint mismatch"):
        P.check_root(root, [tampered, *receipts[1:]])
    with pytest.raises(P.PilotStop, match="charge or cell"):
        tampered["counts"] = dict(tampered["counts"], terminal=forged)
        P.check_root(root, [tampered, *receipts[1:]])
    receipts[0]["audit"].pop()
    with pytest.raises(P.PilotStop):
        P.check_root(root, receipts)
    def invalid(node, config, seeds):
        return [audit.Run(seeds[0], float("nan"), "a"*64)]
    with pytest.raises(audit.AuditStop):
        audit_cell(c, files, files, sha, root["audits"], invalid)
