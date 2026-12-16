"""Synthetic campaign proofs for §4A live policy binding (local/20261216-09).

Fake sidecar, scripted proposer and config-metric worker only; no model service, no real
campaign, no protected data.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from r1.c3 import a4_live_binding as LB
from r1.c3 import live_ablation as LA
from r1.c3.control import RuleController
from r1.c3.d3_controllers import LadderController
from r1.c3.d3_sidecar import D3SidecarPrior, D3SidecarRuleController, SidecarLost
from r1.c3.features import NodeContext
from r1.c3.prior_model import FixedPrior
from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
from r1.c3.train.serialize import POOL
from r1.headroom.scripted_manager import ScriptedRandomManager
from r1.tests.c3_campaign_fixtures import node_context, run_campaign

from autoresearch.control_plane.action_versions import KEEP_RULE_BAYES, VERIFY_RESPONSE_POSTERIOR

SIGMA = 0.005
A1 = [0.3, 0.02, 0.03, 0.08, 0.15, 0.17, 0.10, 0.06, 0.05, 0.02, 0.01, 0.01]
RAW = [0.1, 0.0, 0.0, 0.05, 0.1, 0.15, 0.2, 0.2, 0.1, 0.05, 0.03, 0.02]
EXEC = [0.02] + [0.98 / 11.0] * 11
INERT = [1.0] + [0.0] * 11
SHADOW_A = [0.2] + [0.8 / 11.0] * 11
SHADOW_B = [0.05, 0.0, 0.0, 0.1, 0.2, 0.2, 0.2, 0.1, 0.05, 0.05, 0.03, 0.02]


def _tokenizers():
    tokenizer = lambda text, **kwargs: {"input_ids": text.split()}
    return dict.fromkeys(POOL, tokenizer)


class Sidecars:
    """Start fake sidecars on ephemeral loopback ports and stop them at teardown."""

    def __init__(self, tmp_path):
        self.tmp, self.started, self.n = tmp_path, [], 0

    def start(self, vector):
        self.n += 1
        d = self.tmp / f"pin{self.n}"
        sc = Sidecar(Pin.load(write_fake_pin(d)), FakeLoader({"default": vector}))
        url = sc.start()
        self.started.append(sc)
        prior = D3SidecarPrior(url, FixedPrior(A1, "A1"), name="A5", expected_digest=sc.digest)
        return sc, prior

    def stop(self, sc):
        sc.stop()


@pytest.fixture()
def sidecars(tmp_path):
    s = Sidecars(tmp_path)
    yield s
    for sc in s.started:
        try:
            sc.stop()
        except Exception:
            pass


def _ctx(sigma=SIGMA):
    return node_context(sigma, memory_mode="append_only_summary")


def _donor_bank(target):
    rows = []
    for rem in range(1, 21):
        for cls in ("local", "structural"):
            for k, root in enumerate(("donor__a", "donor__b", "donor__c")):
                rows.append({
                    "proposal_id": f"{root}-{rem}-{cls}",
                    "root_id": root, "task": "digits_mlp",
                    "proposer_revision": LB.PROPOSER_REVISION, "decoding": LB.DECODING,
                    "memory_mode": "append_only_summary", "edit_class": cls,
                    "remaining_workers": rem, "vector": list(target),
                })
    return LA.DonorBank(rows)


def _params(arm, ctx, prior, tmp_path, target, *, shadow_prior=None, supply=None, bank=None):
    ledger = tmp_path / "ledger.jsonl"
    if arm == "F":
        return LB.make_f_arm(ctx, _tokenizers(), prior, ledger_path=ledger, start_id="live__s1",
                             fallback=FixedPrior(A1, "A1"))
    if arm == "M":
        return LB.make_m_arm(ctx, _tokenizers(), bank or _donor_bank(target), ledger_path=ledger,
                             start_id="live__s1", shadow_prior=shadow_prior,
                             fallback=FixedPrior(A1, "A1"))
    if arm == "X":
        return LB.make_x_arm(ctx, _tokenizers(), supply or (lambda view, row: target),
                             ledger_path=ledger, start_id="live__s1", shadow_prior=shadow_prior,
                             fallback=FixedPrior(A1, "A1"))
    if arm == "T":
        return LB.make_t_arm(ctx, _tokenizers(), target, ledger_path=ledger, start_id="live__s1",
                             fallback=FixedPrior(A1, "A1"))
    raise AssertionError(arm)


def _run(tmp_path, ctl, *, seed=3, seeded=True, budget=12, d3=None):
    kw = ctl.campaign_kwargs(W=20, llm_cap=budget) if d3 is None else ctl.campaign_kwargs(
        d3=d3, W=20, llm_cap=budget)
    run_budget = kw.pop("budget", budget)
    return run_campaign(tmp_path, ScriptedRandomManager("digits_mlp", seed=seed, repetition=0),
                        budget=run_budget, memory_mode="append_only_summary", seeded=seeded, **kw)


def _strip_rows(rows):
    out = []
    for r in rows:
        control = dict(r.get("extra", {}).get("control") or {})
        verify = control.get("verify")
        if isinstance(verify, dict):
            verify = {k: v for k, v in verify.items() if k != "prior"}
        keep = r.get("extra", {}).get("keep_rule") or {}
        out.append((r["budget_index"], r["decision"], r["parsed_metrics"], r["delta_vs_best"],
                    keep.get("threshold") if keep.get("applied") else None, verify,
                    control.get("skip_reason")))
    return out


def _verify_records(rows):
    out = []
    for r in rows:
        v = (r.get("extra", {}).get("control") or {}).get("verify")
        if isinstance(v, dict):
            v = {k: x for k, x in v.items() if k != "prior"}
            out.append((r["budget_index"], v))
    return out


def test_temperature_applied_once_to_non_inert_bins_preserving_zero():
    cal = LB.apply_temperature_once(RAW, LB.TEMPERATURE)
    assert cal[0] == RAW[0] and abs(sum(cal) - 1.0) < 1e-12
    again = LB.apply_temperature_once(cal, LB.TEMPERATURE)
    assert again != cal  # temperature is not idempotent: exactly-once matters
    # independent conditional softmax check
    rest = np.array(RAW[1:], float)
    q = rest / rest.sum()
    z = np.full(q.shape, -np.inf)
    z[q > 0] = np.log(q[q > 0]) / LB.TEMPERATURE
    e = np.exp(z - z.max())
    e = e / e.sum()
    assert np.allclose(np.array(cal[1:]), e * rest.sum(), atol=1e-12, rtol=0)
    with pytest.raises(LB.BindingError):
        LB.apply_temperature_once([0.1] * 12, LB.TEMPERATURE)  # sum != 1


def test_equal_supplied_vectors_F_M_X_T_identical_actions_verify_charges_keeps(tmp_path, sidecars):
    target = LB.apply_temperature_once(RAW, LB.TEMPERATURE)
    sc, sp = sidecars.start(RAW)
    results = {}
    for arm in ("F", "M", "X", "T"):
        d = tmp_path / arm
        # X needs its own sidecar prior for shadow; start another fake server for M/X
        if arm in ("M", "X"):
            sc2, shadow = sidecars.start(RAW)
        else:
            shadow = None
        ctx = _ctx()
        ctl = _params(arm, ctx, sp, d, target, shadow_prior=shadow, bank=_donor_bank(target))
        records, events, rows, worker = _run(d, ctl, seed=3, seeded=True, budget=12)
        results[arm] = (rows, worker, ctl)
        assert ctl.ledger.count == ctl.decide_calls
        assert ctl.ledger.verify()["entries"] == ctl.decide_calls
    f_rows, f_worker, f_ctl = results["F"]
    for arm in ("M", "X", "T"):
        a_rows, a_worker, a_ctl = results[arm]
        assert _strip_rows(a_rows) == _strip_rows(f_rows), arm
        assert a_worker.runs == f_worker.runs, arm
        assert _verify_records(a_rows) == _verify_records(f_rows), arm
        assert a_ctl.ledger_seals == f_ctl.ledger_seals
    vr = _verify_records(f_rows)
    if vr:
        assert all(v.get("r") == 2 and len(v.get("seeds", [])) == 2 for _, v in vr)
        assert f_worker.runs == sum(r["decision"] != "skipped" for r in f_rows) + 4 * len(vr)
    # released operational A5 wiring is untouched in every arm
    for arm, (_, _, a_ctl) in results.items():
        assert a_ctl.controller.verify_runs == 2 and a_ctl.controller.verify is True
        kw = a_ctl.campaign_kwargs(W=20, llm_cap=12)
        assert kw["verify_runs"] == 2 and kw["action_versions"].keep_rule == KEEP_RULE_BAYES
        assert kw["action_versions"].verify_response == VERIFY_RESPONSE_POSTERIOR
        assert kw["controller"] is a_ctl


def test_F_matches_released_A5_path_and_temperature_once(tmp_path, sidecars):
    target = LB.apply_temperature_once(RAW, LB.TEMPERATURE)
    sc, sp = sidecars.start(RAW)
    ctx = _ctx()
    f_ctl = _params("F", ctx, sp, tmp_path / "f", target)
    _, _, f_rows, f_worker = _run(tmp_path / "f", f_ctl, seed=3, seeded=True, budget=12)
    # released D3SidecarRuleController with an equivalent calibrated FixedPrior
    class OnProgressFixed(FixedPrior):
        def forecast(self, row, on_progress=None):
            return super().forecast(row)
    direct = D3SidecarRuleController(OnProgressFixed(target, "A5"), ctx, tokenizers=_tokenizers(),
                                     fallback=FixedPrior(A1, "A1"))
    dkw = direct.campaign_kwargs(W=20, llm_cap=12)
    dbudget = dkw.pop("budget", 12)
    _, _, d_rows, d_worker = run_campaign(
        tmp_path / "d", ScriptedRandomManager("digits_mlp", seed=3, repetition=0), budget=dbudget,
        memory_mode="append_only_summary", seeded=True, **dkw)
    assert _strip_rows(f_rows) == _strip_rows(d_rows)
    assert _verify_records(f_rows) == _verify_records(d_rows)
    assert f_worker.runs == d_worker.runs
    assert f_ctl.prior.temperature_applications >= 1  # one per F forecast
    # F policy probs are calibrated once, not raw and not twice-calibrated
    e1 = [e["payload"]["detail"] for e in [json.loads(l) for l in (tmp_path / "f" / "events.jsonl").read_text().splitlines()]
          if e.get("event_type") == "control_decision" and e["payload"]["epoch"] == "E1"
          and "probs" in (e["payload"].get("detail") or {})]
    assert e1 and all(np.allclose(d["probs"], target, atol=1e-12, rtol=0) for d in e1)
    assert not np.allclose(target, LB.apply_temperature_once(target, LB.TEMPERATURE))


def test_one_changed_vector_first_difference_at_that_decision(tmp_path, sidecars):
    sc, sp = sidecars.start(SHADOW_A)
    # baseline X with an execute-favoring vector
    ctx = _ctx()
    base_ctl = _params("X", ctx, sp, tmp_path / "base", EXEC, shadow_prior=sp,
                       supply=lambda view, row: EXEC)
    _, _, base_rows, _ = _run(tmp_path / "base", base_ctl, seed=3, seeded=True, budget=12)
    changed_budget = next(r["budget_index"] for r in base_rows
                          if r["budget_index"] >= 2 and r["decision"] != "skipped")
    calls = []

    def supply(view, row):
        b = int(view.budget_index)
        calls.append(b)
        return INERT if b == changed_budget else EXEC

    alt_ctl = _params("X", ctx, sp, tmp_path / "alt", EXEC, shadow_prior=sp, supply=supply)
    _, _, alt_rows, _ = _run(tmp_path / "alt", alt_ctl, seed=3, seeded=True, budget=12)
    base_by = {r["budget_index"]: r for r in base_rows}
    alt_by = {r["budget_index"]: r for r in alt_rows}
    assert changed_budget in calls
    before = [b for b in sorted(base_by) if b < changed_budget]
    assert all(base_by[b]["decision"] == alt_by[b]["decision"] for b in before)
    assert base_by[changed_budget]["decision"] != alt_by[changed_budget]["decision"]
    assert alt_by[changed_budget]["decision"] == "skipped"
    first_diff = min(b for b in sorted(set(base_by) | set(alt_by))
                     if (base_by.get(b, {}).get("decision") != alt_by.get(b, {}).get("decision")))
    assert first_diff == changed_budget


@pytest.mark.parametrize("arm", ["M", "X"])
def test_shadow_sidecar_after_seal_and_invisible_to_policy(tmp_path, sidecars, arm):
    target = EXEC
    sc_a, sp_a = sidecars.start(SHADOW_A)
    sc_b, sp_b = sidecars.start(SHADOW_B)
    ctx = _ctx()
    runs = []
    for name, shadow in (("a", sp_a), ("b", sp_b)):
        d = tmp_path / f"{arm}_{name}"
        ctl = _params(arm, ctx, sp_a, d, target, shadow_prior=shadow,
                      supply=lambda view, row: target, bank=_donor_bank(target))
        _, _, rows, worker = _run(d, ctl, seed=3, seeded=True, budget=8)
        runs.append((rows, worker, ctl))
    a_rows, a_worker, a_ctl = runs[0]
    b_rows, b_worker, b_ctl = runs[1]
    assert _strip_rows(a_rows) == _strip_rows(b_rows)
    assert _verify_records(a_rows) == _verify_records(b_rows)
    assert a_worker.runs == b_worker.runs
    assert a_ctl.shadow_records and b_ctl.shadow_records
    assert len(a_ctl.shadow_records) == len(b_ctl.shadow_records)
    # Shadow vectors differ, but policy probs remain the supplied target in every decision.
    assert any(r["shadow_vector"] != s["shadow_vector"]
               for r, s in zip(a_ctl.shadow_records, b_ctl.shadow_records))
    for ctl in (a_ctl, b_ctl):
        ledger_records = ctl.ledger.records_for_audit()
        for rec in ctl.shadow_records:
            assert rec["ledger_seq_after_action_seal"] >= 1
            entry = ledger_records[rec["ledger_seq_after_action_seal"] - 1]
            assert entry["hash"] == rec["action_sealed_ledger_hash"]
            assert entry["record"]["randomization"]["request_index"] == rec["budget_index"]
        events = [json.loads(l) for l in (Path(str(ctl.ledger.path)).parent / "events.jsonl").read_text().splitlines()]
        e1 = [e["payload"]["detail"] for e in events if e["event_type"] == "control_decision"
              and e["payload"]["epoch"] == "E1" and "probs" in (e["payload"].get("detail") or {})]
        assert e1 and all(np.allclose(d["probs"], target, atol=1e-12, rtol=0) for d in e1)
    # the fake sidecar was called once per shadow decision only
    assert sc_a.calls == len(a_ctl.shadow_records) and sc_b.calls == len(b_ctl.shadow_records)


def test_sidecar_lost_propagates_in_every_arm(tmp_path, sidecars):
    for arm in ("F", "M", "X"):
        sc, sp = sidecars.start(SHADOW_A)
        sidecars.stop(sc)
        ctx = _ctx()
        ctl = _params(arm, ctx, sp, tmp_path / arm, EXEC, shadow_prior=sp,
                      supply=lambda view, row: EXEC, bank=_donor_bank(EXEC))
        with pytest.raises(SidecarLost):
            _run(tmp_path / arm, ctl, seed=3, seeded=True, budget=6)


def test_ladder_arm_released_controller_g2_and_ledger(tmp_path):
    ctx = _ctx()
    ctl = LB.make_ladder_arm(ctx, ledger_path=tmp_path / "ladder-ledger.jsonl", start_id="live__s1")
    assert isinstance(ctl.controller, LadderController)
    g2 = LA.load_g2_ladder()
    assert ctl.controller.c == g2["digits_mlp"]["c"] == -1.3
    assert ctl.controller.eta == ctl.controller.c * SIGMA
    assert ctl.controller.rule_layer is False
    lkw = ctl.campaign_kwargs(d3=False, W=20, llm_cap=8)
    lbudget = lkw.pop("budget", 8)
    _, events, rows, worker = run_campaign(
        tmp_path, ScriptedRandomManager("digits_mlp", seed=5, repetition=0), budget=lbudget,
        memory_mode="append_only_summary", **lkw)
    assert "skipped" not in [r["decision"] for r in rows]
    eta = ctl.controller.eta
    for r in rows[1:]:
        if r["delta_vs_best"] is not None:
            assert (r["decision"] == "kept") == (r["delta_vs_best"] > eta)
    assert not [e for e in events if e["event_type"] == "control_decision" and e["payload"]["action"] == "verify"]
    assert ctl.ledger.count == ctl.decide_calls == ctl.ledger_seals
    assert ctl.ledger.verify()["entries"] == ctl.ledger_seals
    assert not ctl.shadow_records
    rec = ctl.ledger.records_for_audit()[0]["record"]
    assert rec["thresholds"]["ladder_c"] == -1.3 and rec["thresholds"]["ladder_eta"] == eta
    assert rec["model_pin"]["G2_sha256"] == LA.G2_SHA256


def test_shared_rule_layer_is_replay_only_and_ledger_coinage(tmp_path, sidecars):
    import inspect
    from r1.c3 import live_ablation as la
    doc = inspect.getdoc(la.SharedRuleLayer)
    assert "REPLAY-ONLY" in doc and "a4_live_binding" in doc
    # F/M/X records have vector hashes; M records donor/cell/draws; X records context only
    sc, sp = sidecars.start(RAW)
    ctx = _ctx()
    target = LB.apply_temperature_once(RAW, LB.TEMPERATURE)
    f = _params("F", ctx, sp, tmp_path / "f2", target)
    m = _params("M", ctx, sp, tmp_path / "m2", target, shadow_prior=sp, bank=_donor_bank(target))
    _run(tmp_path / "f2", f, seed=3, seeded=True, budget=5)
    _run(tmp_path / "m2", m, seed=3, seeded=True, budget=5)
    for ctl in (f, m):
        recs = ctl.ledger.records_for_audit()
        e1 = [e["record"] for e in recs if e["record"]["randomization"]["epoch"] == "E1"]
        assert any(r["supplied_vector_sha256"] for r in e1)
        assert all(r["supplied_vector_sha256"] for r in e1 if r["randomization"].get("prior_version"))
        assert all(e["record"]["calibration_pin"]["temperature"] == LB.TEMPERATURE for e in recs)
    mrecs = [e["record"] for e in m.ledger.records_for_audit()]
    assert any(r["donor_id"] != "none" and r["matching_cell"] and r["draw_indices"] for r in mrecs)
    frec = [e["record"] for e in f.ledger.records_for_audit()
            if e["record"]["randomization"]["epoch"] == "E1"
            and e["record"]["randomization"].get("prior_version")]
    assert frec and all(r["original_vector_sha256"] and r["original_vector_sha256"] != r["supplied_vector_sha256"]
                        for r in frec)

