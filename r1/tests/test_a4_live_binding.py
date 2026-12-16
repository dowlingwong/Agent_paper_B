"""Synthetic campaign proofs for §4A live policy binding (local/20261216-10).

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
from r1.c3.d3.learned import FrozenA5Loader, FrozenA5Pin
from r1.c3.d3_controllers import LadderController
from r1.c3.d3_sidecar import D3SidecarPrior, D3SidecarRuleController, SidecarLost
from r1.c3.features import NodeContext
from r1.c3.prior_model import FixedPrior
from r1.c3.serve import FakeLoader, Pin, Sidecar, write_fake_pin
from r1.c3.train.serialize import POOL
from r1.headroom.scripted_manager import ScriptedRandomManager
from r1.tests.c3_campaign_fixtures import node_context, run_campaign

from autoresearch.control_plane.action_versions import KEEP_RULE_BAYES, VERIFY_RESPONSE_POSTERIOR
from autoresearch.control_plane.controller import ControlDecision

SIGMA = 0.005
A1 = [0.3, 0.02, 0.03, 0.08, 0.15, 0.17, 0.10, 0.06, 0.05, 0.02, 0.01, 0.01]
RAW = [0.1, 0.0, 0.0, 0.05, 0.1, 0.15, 0.2, 0.2, 0.1, 0.05, 0.03, 0.02]
EXEC = [0.02] + [0.98 / 11.0] * 11
INERT = [1.0] + [0.0] * 11
SHADOW_A = [0.2] + [0.8 / 11.0] * 11
SHADOW_B = [0.05, 0.0, 0.0, 0.1, 0.2, 0.2, 0.2, 0.1, 0.05, 0.05, 0.03, 0.02]
SHADOW_X_A = [0.15] + [0.85 / 11.0] * 11
SHADOW_X_B = [0.01] + [0.99 / 11.0] * 11


def _tokenizers():
    tokenizer = lambda text, **kwargs: {"input_ids": text.split()}
    return dict.fromkeys(POOL, tokenizer)


class Sidecars:
    """Start fake sidecars on ephemeral loopback ports and stop them at teardown."""

    def __init__(self, tmp_path):
        self.tmp, self.started, self.n = tmp_path, [], 0

    def start(self, vector, *, loader=None, pin=None):
        self.n += 1
        d = self.tmp / f"pin{self.n}"
        if pin is None:
            pin = Pin.load(write_fake_pin(d))
            loader = loader or FakeLoader({"default": vector})
        sc = Sidecar(pin, loader)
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


def _params(arm, ctx, prior, tmp_path, target, *, shadow_prior=None, supply=None, shadow_x=None,
            shadow_log_path=None):
    ledger = tmp_path / "ledger.jsonl"
    shadow = shadow_log_path or (tmp_path / "shadow.jsonl")
    if arm == "F":
        return LB.make_f_arm(ctx, _tokenizers(), prior, ledger_path=ledger, start_id="live__s1",
                             fallback=FixedPrior(A1, "A1"),
                             shadow_x=shadow_x or (lambda view, row: SHADOW_X_A),
                             shadow_log_path=shadow)
    if arm == "X":
        return LB.make_x_arm(ctx, _tokenizers(), supply or (lambda view, row: target),
                             ledger_path=ledger, start_id="live__s1",
                             shadow_prior=shadow_prior or prior, fallback=FixedPrior(A1, "A1"),
                             shadow_log_path=shadow)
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


def _control_events(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()
            if json.loads(line).get("event_type") == "control_decision"]


def test_apply_temperature_once_is_offline_only_helper():
    cal = LB.apply_temperature_once(RAW, LB.TEMPERATURE)
    assert cal[0] == RAW[0] and abs(sum(cal) - 1.0) < 1e-12
    again = LB.apply_temperature_once(cal, LB.TEMPERATURE)
    assert again != cal  # temperature is not idempotent: exactly-once matters
    rest = np.array(RAW[1:], float)
    q = rest / rest.sum()
    z = np.full(q.shape, -np.inf)
    z[q > 0] = np.log(q[q > 0]) / LB.TEMPERATURE
    e = np.exp(z - z.max())
    e = e / e.sum()
    assert np.allclose(np.array(cal[1:]), e * rest.sum(), atol=1e-12, rtol=0)
    with pytest.raises(LB.BindingError):
        LB.apply_temperature_once([0.1] * 12, LB.TEMPERATURE)


def test_released_sidecar_vector_reaches_F_rule_unchanged_and_bin0_recorded(tmp_path, sidecars):
    sc, sp = sidecars.start(RAW)
    ctx = _ctx()
    f_ctl = _params("F", ctx, sp, tmp_path / "f", RAW)
    _, events, rows, worker = _run(tmp_path / "f", f_ctl, seed=3, seeded=True, budget=12)
    e1 = [e["payload"]["detail"] for e in _control_events(tmp_path / "f" / "events.jsonl")
          if e["payload"]["epoch"] == "E1" and "probs" in (e["payload"].get("detail") or {})]
    assert e1 and all(d["probs"] == RAW for d in e1)  # exact: no second temperature scaling
    assert all(d["f_bin0"] == RAW[0] and d["f_temperature_applied"] is False for d in e1)
    assert not np.allclose(RAW, LB.apply_temperature_once(RAW, LB.TEMPERATURE))
    recs = [x["record"] for x in f_ctl.ledger.records_for_audit()]
    assert recs and all(r["supplied_bin0"] is not None for r in recs if r["randomization"].get("prior_version"))
    for r in recs:
        if r["randomization"].get("prior_version"):
            assert r["supplied_bin0"] == RAW[0]
            assert r["original_vector_sha256"] == r["supplied_vector_sha256"]
            assert r["calibration_pin"]["temperature_applied"] is False
    # CPU shadow X was computed on F's history, after the action seal and outside the policy.
    assert f_ctl.shadow_records and all(r["shadow_arm"] == "X" and r["epoch"] == "E1"
                                        for r in f_ctl.shadow_records)
    assert all(r["shadow_vector"] == SHADOW_X_A for r in f_ctl.shadow_records)
    ledger = f_ctl.ledger.records_for_audit()
    for rec in f_ctl.shadow_records:
        entry = ledger[rec["ledger_seq_after_action_seal"] - 1]
        assert entry["hash"] == rec["action_sealed_ledger_hash"]


def test_equal_supplied_vectors_F_X_identical_actions_verify_charges_keeps(tmp_path, sidecars):
    target = RAW
    sc, sp = sidecars.start(RAW)
    results = {}
    for arm in ("F", "X"):
        d = tmp_path / arm
        shadow = sidecars.start(RAW)[1] if arm == "X" else None
        ctx = _ctx()
        ctl = _params(arm, ctx, sp, d, target, shadow_prior=shadow)
        records, events, rows, worker = _run(d, ctl, seed=3, seeded=True, budget=12)
        results[arm] = (rows, worker, ctl)
        assert ctl.ledger.count == ctl.decide_calls
        assert ctl.ledger.verify()["entries"] == ctl.decide_calls
        assert ctl.shadow_records
    f_rows, f_worker, f_ctl = results["F"]
    x_rows, x_worker, x_ctl = results["X"]
    assert _strip_rows(x_rows) == _strip_rows(f_rows)
    assert x_worker.runs == f_worker.runs
    assert _verify_records(x_rows) == _verify_records(f_rows)
    assert x_ctl.ledger_seals == f_ctl.ledger_seals
    vr = _verify_records(f_rows)
    if vr:
        assert all(v.get("r") == 2 and len(v.get("seeds", [])) == 2 for _, v in vr)
        assert f_worker.runs == sum(r["decision"] != "skipped" for r in f_rows) + 4 * len(vr)
    for arm, (_, _, a_ctl) in results.items():
        assert a_ctl.controller.verify_runs == 2 and a_ctl.controller.verify is True
        kw = a_ctl.campaign_kwargs(W=20, llm_cap=12)
        assert kw["verify_runs"] == 2 and kw["action_versions"].keep_rule == KEEP_RULE_BAYES
        assert kw["action_versions"].verify_response == VERIFY_RESPONSE_POSTERIOR
        assert kw["controller"] is a_ctl


def test_F_matches_released_A5_path(tmp_path, sidecars):
    target = RAW
    sc, sp = sidecars.start(RAW)
    ctx = _ctx()
    f_ctl = _params("F", ctx, sp, tmp_path / "f", target)
    _, _, f_rows, f_worker = _run(tmp_path / "f", f_ctl, seed=3, seeded=True, budget=12)
    # released D3SidecarRuleController with an equivalent fixed prior carrying the reply unchanged
    class OnProgressFixed(FixedPrior):
        def forecast(self, row, on_progress=None):
            return super().forecast(row)
    direct = D3SidecarRuleController(OnProgressFixed(RAW, "A5"), ctx, tokenizers=_tokenizers(),
                                     fallback=FixedPrior(A1, "A1"))
    dkw = direct.campaign_kwargs(W=20, llm_cap=12)
    dbudget = dkw.pop("budget", 12)
    _, _, d_rows, d_worker = run_campaign(
        tmp_path / "d", ScriptedRandomManager("digits_mlp", seed=3, repetition=0), budget=dbudget,
        memory_mode="append_only_summary", seeded=True, **dkw)
    assert _strip_rows(f_rows) == _strip_rows(d_rows)
    assert _verify_records(f_rows) == _verify_records(d_rows)
    assert f_worker.runs == d_worker.runs
    assert f_ctl.prior.forecast_calls == len(f_ctl.shadow_records)


def test_frozen_A5_loader_probabilities_local_service_and_F_arm_equal_exactly(tmp_path, sidecars):
    # Dummy pinned files that satisfy Pin/FrozenA5Pin verification without torch or a model.
    base = tmp_path / "base"
    base.mkdir()
    (base / "config.json").write_text("{}\n")
    cal = tmp_path / "calibration.json"
    cal.write_text(json.dumps({"temperature": LB.TEMPERATURE}))
    base_file = base / "config.json"
    import hashlib

    def h(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()

    cal_entry = {"path": str(cal), "sha256": h(cal)}
    files = {
        "base/config.json": {"path": str(base_file), "sha256": h(base_file)},
        "adapter": cal_entry, "head": cal_entry, "manifest": cal_entry, "calibration": cal_entry,
        "p4_arm_pin": cal_entry, "host_config": cal_entry, "arms_frozen": cal_entry,
    }
    pin = FrozenA5Pin("A5", "fake@rev", files, {"family": "kev", "base_path": str(base)})
    logits = np.array([-1.0, -2.0, -1.5, -0.5, 0.0, 0.5, 1.0, 1.5, 0.8, 0.2, -0.3, -0.9])

    class Logits:
        def cpu(self):
            return self

        def numpy(self):
            return logits

    prob = FrozenA5Loader()._probabilities(pin, object())
    released = prob(Logits())
    # The released local service applies its own normalisation on top of the loader output.
    from r1.c3 import serve as SV
    released_service = SV._validate(released)
    assert released_service != LB.apply_temperature_once(RAW, LB.TEMPERATURE)

    class FrozenLogitsLoader:
        def load(self, p):
            return lambda row: prob(Logits())

    sc, sp = sidecars.start(None, loader=FrozenLogitsLoader(), pin=pin)
    ctx = _ctx()
    f_ctl = _params("F", ctx, sp, tmp_path / "f", RAW)
    _run(tmp_path / "f", f_ctl, seed=3, seeded=True, budget=8)
    events = _control_events(tmp_path / "f" / "events.jsonl")
    details = [e["payload"]["detail"] for e in events
               if e["payload"]["epoch"] == "E1" and "probs" in (e["payload"].get("detail") or {})]
    assert details and all(d["probs"] == released_service for d in details)
    assert all(d["f_bin0"] == released_service[0] for d in details)
    # and not the double-scaled conditional temperature vector
    assert all(d["probs"] != list(LB.apply_temperature_once(RAW, LB.TEMPERATURE)) for d in details)


def test_one_changed_vector_first_difference_at_that_decision(tmp_path, sidecars):
    sc, sp = sidecars.start(SHADOW_A)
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


def test_shadows_on_both_histories_after_seal_and_invisible_to_policy(tmp_path, sidecars):
    ctx = _ctx()
    # X campaign: shadow F (actual-edit sidecar) on X's history, twice with different shadow replies.
    sc_a, sp_a = sidecars.start(SHADOW_A)
    sc_b, sp_b = sidecars.start(SHADOW_B)
    runs = []
    for name, shadow in (("a", sp_a), ("b", sp_b)):
        d = tmp_path / f"X_{name}"
        ctl = _params("X", ctx, sp_a, d, EXEC, shadow_prior=shadow, supply=lambda view, row: EXEC)
        _, _, rows, worker = _run(d, ctl, seed=3, seeded=True, budget=8)
        runs.append((rows, worker, ctl))
    a_rows, a_worker, a_ctl = runs[0]
    b_rows, b_worker, b_ctl = runs[1]
    assert _strip_rows(a_rows) == _strip_rows(b_rows)
    assert _verify_records(a_rows) == _verify_records(b_rows)
    assert a_worker.runs == b_worker.runs
    assert a_ctl.shadow_records and b_ctl.shadow_records
    assert all(r["shadow_arm"] == "F" and r["epoch"] == "E1" for r in a_ctl.shadow_records)
    assert any(r["shadow_vector"] != s["shadow_vector"]
               for r, s in zip(a_ctl.shadow_records, b_ctl.shadow_records))
    for ctl in (a_ctl, b_ctl):
        ledger = ctl.ledger.records_for_audit()
        for rec in ctl.shadow_records:
            assert rec["ledger_seq_after_action_seal"] >= 1
            entry = ledger[rec["ledger_seq_after_action_seal"] - 1]
            assert entry["hash"] == rec["action_sealed_ledger_hash"]
            assert entry["record"]["randomization"]["request_index"] == rec["budget_index"]
        events = _control_events(Path(str(ctl.ledger.path)).parent / "events.jsonl")
        e1 = [e["payload"]["detail"] for e in events if e["payload"]["epoch"] == "E1"
              and "probs" in (e["payload"].get("detail") or {})]
        assert e1 and all(np.allclose(d["probs"], EXEC, atol=1e-12, rtol=0) for d in e1)
    assert sc_a.calls == len(a_ctl.shadow_records) and sc_b.calls == len(b_ctl.shadow_records)

    # F campaign: CPU shadow X on F's history, twice with different shadow X vectors.
    sc_c, sp_c = sidecars.start(RAW)
    fruns = []
    for name, shadow_vec in (("a", SHADOW_X_A), ("b", SHADOW_X_B)):
        d = tmp_path / f"F_{name}"
        ctl = _params("F", ctx, sp_c, d, RAW, shadow_x=lambda view, row, v=shadow_vec: v)
        _, _, rows, worker = _run(d, ctl, seed=3, seeded=True, budget=8)
        fruns.append((rows, worker, ctl))
    fa_rows, fa_worker, fa_ctl = fruns[0]
    fb_rows, fb_worker, fb_ctl = fruns[1]
    assert _strip_rows(fa_rows) == _strip_rows(fb_rows)
    assert _verify_records(fa_rows) == _verify_records(fb_rows)
    assert fa_worker.runs == fb_worker.runs
    assert fa_ctl.shadow_records and all(r["shadow_arm"] == "X" for r in fa_ctl.shadow_records)
    assert any(r["shadow_vector"] != s["shadow_vector"]
               for r, s in zip(fa_ctl.shadow_records, fb_ctl.shadow_records))
    for ctl in (fa_ctl, fb_ctl):
        events = _control_events(Path(str(ctl.ledger.path)).parent / "events.jsonl")
        e1 = [e["payload"]["detail"] for e in events if e["payload"]["epoch"] == "E1"
              and "probs" in (e["payload"].get("detail") or {})]
        assert e1 and all(d["probs"] == RAW for d in e1)
        ledger = ctl.ledger.records_for_audit()
        for rec in ctl.shadow_records:
            assert ledger[rec["ledger_seq_after_action_seal"] - 1]["hash"] == rec["action_sealed_ledger_hash"]


def test_E2_forecast_is_shadowed_after_action_seal_for_both_histories(tmp_path, sidecars):
    # A stub controller that forces one fresh E2 forecast through keep_prior.
    class E2Controller:
        deterministic = True
        version = "a4_e2_stub/v1"
        verify_runs = 2
        g = 0.0005
        sigma_cmp = {"local": SIGMA, "structural": SIGMA}

        def __init__(self, prior, ctx):
            self.prior, self.ctx = prior, ctx

        def campaign_kwargs(self, **kwargs):
            return {"controller": self}

        def keep_prior(self, view):
            self.prior.forecast({"node": "digits_mlp", "features": {},
                                 "prompt": {"state": "s", "proposal": "p"}})
            return {"mu": 0.0, "tau": SIGMA, "sigma": SIGMA}

        def decide(self, view, mask):
            return ControlDecision("continue", {}, self.version, "hash", detail={"epoch": view.epoch})

    class View:
        def __init__(self, epoch):
            self.epoch, self.budget_index = epoch, 2
            self.budget = {}
            self.ledger_prefix = ()

        def canonical_payload(self):
            return {"ledger_prefix": [], "proposal": {}}

    sc, sp = sidecars.start(RAW)
    ctx = _ctx()
    prior_f = LB.ReleasedSidecarPrior(sp, name="A5")
    ctl_f = LB.LiveA4Arm("F", E2Controller(prior_f, ctx), ledger_path=tmp_path / "f.jsonl",
                         start_id="s", prior=prior_f, shadow_x=lambda view, row: SHADOW_X_A,
                         shadow_log_path=tmp_path / "f_shadow.jsonl")
    e2 = View("E2")
    ctl_f.keep_prior(e2)
    d = ctl_f.decide(e2, {})
    assert ctl_f.shadow_records and ctl_f.shadow_records[-1]["epoch"] == "E2"
    assert ctl_f.shadow_records[-1]["shadow_arm"] == "X"
    assert d.detail["f_bin0"] == RAW[0]
    assert ctl_f.ledger.records_for_audit()[-1]["record"]["supplied_bin0"] == RAW[0]

    sc_x, sp_x = sidecars.start(SHADOW_A)
    prior_x = LB.SuppliedVectorPrior(lambda view, row: EXEC, arm="X")
    ctl_x = LB.LiveA4Arm("X", E2Controller(prior_x, ctx), ledger_path=tmp_path / "x.jsonl",
                         start_id="s", prior=prior_x, shadow_prior=sp_x,
                         shadow_log_path=tmp_path / "x_shadow.jsonl")
    ctl_x.keep_prior(View("E2"))
    ctl_x.decide(View("E2"), {})
    assert ctl_x.shadow_records and ctl_x.shadow_records[-1]["epoch"] == "E2"
    assert ctl_x.shadow_records[-1]["shadow_arm"] == "F"
    assert np.allclose(ctl_x.shadow_records[-1]["shadow_vector"], SHADOW_A, atol=1e-15, rtol=0)


def test_sidecar_lost_propagates_in_every_arm(tmp_path, sidecars):
    for arm in ("F", "X"):
        sc, sp = sidecars.start(SHADOW_A)
        sidecars.stop(sc)
        ctx = _ctx()
        ctl = _params(arm, ctx, sp, tmp_path / arm, EXEC, shadow_prior=sp,
                      supply=lambda view, row: EXEC)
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
    assert "OFFLINE RECORD ONLY" in inspect.getdoc(la.DonorBank)
    assert LB.LIVE_ARMS == ("F", "X", "L") and "M" not in LB.A4_ARMS and not hasattr(LB, "make_m_arm")
    assert "no live M arm" in (LB.__doc__ or "")
    with pytest.raises(LB.BindingError):
        LB.LiveA4Arm("M", None, ledger_path=tmp_path / "never.jsonl", start_id="s",
                     shadow_prior=None)
    with pytest.raises(LB.BindingError):
        LB.LiveA4Arm("F", None, ledger_path=tmp_path / "never.jsonl", start_id="s")
    with pytest.raises(LB.BindingError):
        LB.LiveA4Arm("X", None, ledger_path=tmp_path / "never.jsonl", start_id="s")
    sc, sp = sidecars.start(RAW)
    ctx = _ctx()
    f = _params("F", ctx, sp, tmp_path / "f2", RAW)
    x = _params("X", ctx, sp, tmp_path / "x2", EXEC, shadow_prior=sp)
    _run(tmp_path / "f2", f, seed=3, seeded=True, budget=5)
    _run(tmp_path / "x2", x, seed=3, seeded=True, budget=5)
    for ctl in (f, x):
        recs = ctl.ledger.records_for_audit()
        e1 = [e["record"] for e in recs if e["record"]["randomization"]["epoch"] == "E1"]
        assert any(r["supplied_vector_sha256"] for r in e1)
        assert all(r["supplied_vector_sha256"] for r in e1 if r["randomization"].get("prior_version"))
    frec = [e["record"] for e in f.ledger.records_for_audit()
            if e["record"]["randomization"]["epoch"] == "E1"
            and e["record"]["randomization"].get("prior_version")]
    assert frec and all(r["original_vector_sha256"] == r["supplied_vector_sha256"] for r in frec)
    assert frec and all(r["supplied_bin0"] == RAW[0] and r["calibration_pin"]["temperature_applied"] is False
                        for r in frec)
    xrecs = [e["record"] for e in x.ledger.records_for_audit()]
    assert all(r["donor_id"] == "none" and r["matching_cell"] == [] for r in xrecs)
    assert x.shadow_records and all(r["visibility"].startswith("shadow-only") for r in x.shadow_records)
