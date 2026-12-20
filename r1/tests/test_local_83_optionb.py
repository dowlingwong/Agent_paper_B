"""Local -83 batch 3 item 1: option-(b) LLM-call and token accounting across a pause (fresh processes).

Uninterrupted vs split runs of the production proposer stack (option-(b) manager -> _BudgetedManager ->
_B4FLimitedManager) on Compute's stub transport, plus per-item drops and refusals. CPU only.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
RESULTS = Path(os.environ["LOCAL83_RESULTS"]) if os.environ.get("LOCAL83_RESULTS") else None

# 20 decisions (budget indices 0..19); E1 revision calls at 4, 10, 16; a length stop at 3, 10, 17; parse failures
# at 5, 16; one dropped response at index 8 (the bounded retry answers it).
MIXED = [[i, 0] for i in range(20)]
for _i in (16, 10, 4):
    MIXED.insert(MIXED.index([_i, 0]) + 1, [_i, 1])
MIXED_LOSE = {"8:0": 1}
WORST = [[i, 0] for i in range(15)]           # worst-case usage; a lost response at index 11 needs a retry
COMPARE = ("proposals", "seeds", "summary", "records", "reservation", "meter_sent", "guard_requests",
           "limits_counts", "ended", "meter_covers_answered")


def drive(tmp: Path, name: str, args: dict) -> dict:
    tmp.mkdir(parents=True, exist_ok=True)
    args = dict(args, out=str(tmp / f"{name}.out.json"))
    path = tmp / f"{name}.args.json"
    path.write_text(json.dumps(args))
    proc = subprocess.run([sys.executable, "-B", "-m", "r1.tests.local_83_optionb", str(path)],
                          cwd=REPO, capture_output=True, text=True, env=dict(os.environ), timeout=300)
    assert proc.returncode == 0, proc.stderr[-4000:]
    return json.loads((tmp / f"{name}.out.json").read_text())


def full(tmp: Path, name: str, calls, **kw) -> dict:
    return drive(tmp, name, {"mode": "full", "calls": calls, **kw})


def split(tmp: Path, name: str, calls, cuts: list[int], *, drop_at_resume=(), **kw) -> dict:
    ckpt = tmp / f"{name}.ckpt.json"
    bounds = [0] + sorted(cuts) + [len(calls)]
    segs, proposals, seeds, expected = [], [], [], []
    for n in range(len(bounds) - 1):
        args = {"mode": "full" if n == 0 else "resume", "calls": calls, "start": bounds[n], "stop": bounds[n + 1],
                "ckpt": str(ckpt), **kw}
        if n > 0:
            args["drop"] = list(drop_at_resume)
        out = drive(tmp, f"{name}-seg{n}", args)
        segs.append(out)
        if out["status"] == "refused":
            break
        proposals += out["proposals"]
        seeds += out["seeds"]
        expected += out["expected_seeds"]
        if out["status"] != "paused":
            break
    last = dict(segs[-1])
    last.update(proposals=proposals, seeds=seeds, expected_seeds=expected, segments=len(segs),
                checkpoints=[s.get("checkpoint_sha256") for s in segs if s.get("checkpoint_sha256")])
    return last


def first_divergence(a: dict, b: dict) -> dict | None:
    for key in COMPARE:
        if a.get(key) != b.get(key):
            va, vb = a.get(key), b.get(key)
            if isinstance(va, list) and isinstance(vb, list):
                for i, (x, y) in enumerate(zip(va, vb)):
                    if x != y:
                        return {"field": key, "position": i, "uninterrupted": str(x)[:300], "split": str(y)[:300]}
                return {"field": key, "length": [len(va), len(vb)]}
            if isinstance(va, dict) and isinstance(vb, dict):
                keys = sorted(k for k in set(va) | set(vb) if va.get(k) != vb.get(k))
                return {"field": key, "keys": keys[:20],
                        "uninterrupted": {k: str(va.get(k))[:120] for k in keys[:6]},
                        "split": {k: str(vb.get(k))[:120] for k in keys[:6]}}
            return {"field": key, "uninterrupted": str(va)[:300], "split": str(vb)[:300]}
    return None


def record(name: str, data) -> None:
    if RESULTS is not None:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / f"optionb_{name}.json").write_text(json.dumps(data, sort_keys=True, indent=1, default=str))


@pytest.fixture(scope="module")
def mixed_full(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("mixed")
    return full(tmp, "full", MIXED, lose=MIXED_LOSE)


def test_uninterrupted_control_is_stable_and_exercises_the_accounting(tmp_path, mixed_full):
    again = full(tmp_path, "again", MIXED, lose=MIXED_LOSE)
    assert first_divergence(mixed_full, again) is None
    s = mixed_full["summary"]
    assert mixed_full["status"] == "complete" and mixed_full["ended"] is None
    assert (s["attempted_calls"], s["answered_calls"], s["failed_calls"]) == (23, 23, 0)
    assert (s["sends"], s["retries"], s["dropped_sends"]) == (24, 1, 1)
    assert s["length"] == 3 and s["invalid"] == 3 and s["invalid_proposals"] == 6 and s["revisions"] == 3
    assert s["prompt_tokens"] > 0 and s["generated_tokens"] > 0
    assert mixed_full["meter_sent"] == 24 and mixed_full["guard_requests"] == 24
    assert mixed_full["limits_counts"]["manager_calls"] == 23
    assert mixed_full["seeds"] == mixed_full["expected_seeds"]
    record("mixed_full", {k: mixed_full[k] for k in ("summary", "reservation", "meter_sent", "guard_requests",
                                                      "limits_counts")})


@pytest.mark.parametrize("cuts", [[3], [9], [12], [22], [3, 9, 12, 22]], ids=["early", "at_retry", "middle",
                                                                             "last", "multiple"])
def test_split_equals_uninterrupted(tmp_path, mixed_full, cuts):
    sp = split(tmp_path, "split", MIXED, cuts, lose=MIXED_LOSE)
    div = first_divergence(mixed_full, sp)
    record(f"mixed_split_{'_'.join(map(str, cuts))}", {"first_divergence": div, "segments": sp["segments"],
                                                       "checkpoints": sp["checkpoints"]})
    assert div is None, div
    assert sp["seeds"] == sp["expected_seeds"]


def test_worst_case_refused_retry_is_preserved_across_a_pause(tmp_path):
    fu = full(tmp_path, "full", WORST, worst=True, lose={"11:0": 1})
    assert fu["ended"]["type"] == "RefusedRetry" and fu["ended"]["index"] == 11
    out = {}
    for cuts in ([10], [11], [5, 11]):
        sp = split(tmp_path, f"split{'_'.join(map(str, cuts))}", WORST, cuts, worst=True, lose={"11:0": 1})
        out["_".join(map(str, cuts))] = first_divergence(fu, sp)
    record("worst_refused_retry", {"full_ended": fu["ended"], "reservation": fu["reservation"],
                                   "first_divergence": out})
    assert all(v is None for v in out.values()), out


def test_exhausted_transport_failure_record_survives_a_pause(tmp_path):
    lose = {"13:0": 3}
    fu = full(tmp_path, "full", MIXED, lose=lose)
    assert fu["ended"] is not None and fu["ended"]["index"] == 13
    assert len(fu["records"]["failed_call_attempts"]) == 1
    sp = split(tmp_path, "split", MIXED, [12], lose=lose)
    div = first_divergence(fu, sp)
    record("exhausted_failure", {"full_ended": fu["ended"], "first_divergence": div,
                                 "failed_calls": fu["summary"]["failed_calls"]})
    assert div is None, div


# ------------------------------------------------------------------------------------------- drops

DROPS = ["option_b.proposal_calls", "option_b.option_b_responses", "reservation", "meter", "limits", "guard"]


@pytest.mark.parametrize("item", DROPS)
def test_dropping_an_option_b_item_is_classified(tmp_path, mixed_full, item):
    sp = split(tmp_path, "drop", MIXED, [12], drop_at_resume=[item], lose=MIXED_LOSE)
    div = first_divergence(mixed_full, sp)

    def edits(out):   # the decision-effective part of each proposal (what the worker and the harness act on)
        return [{k: v for k, v in p.items() if k != "extra"} | {"edit": p["extra"].get("structured_edit"),
                "invalid": bool(p["extra"].get("parse_failed") or p["extra"].get("proposal_precondition_failed"))}
                for p in out["proposals"]]

    def call_records(out):  # extra.llm_call is written into the G1 ledger record of the decision
        return [p["extra"].get("llm_call") for p in out["proposals"]]

    decisions_same = edits(sp) == edits(mixed_full) and sp["ended"] == mixed_full["ended"]
    g1_same = call_records(sp) == call_records(mixed_full)
    summary_same = sp["summary"] == mixed_full["summary"]
    loud = (not sp["meter_covers_answered"]) or sp["summary_error"] is not None
    lowered = (sp["guard_requests"] < mixed_full["guard_requests"]
               or sp["limits_counts"]["manager_calls"] < mixed_full["limits_counts"]["manager_calls"])
    cls = ("none" if div is None else "decisions" if not decisions_same
           else "loud_at_terminal" if loud else "g1_record" if not g1_same
           else "allowance_reset" if lowered else "silent_accounting" if not summary_same else "other")
    record(f"drop_{item}", {"class": cls, "first_divergence": div, "summary_same": summary_same,
                            "decisions_same": decisions_same, "g1_call_records_same": g1_same,
                            "summary_error": sp["summary_error"],
                            "meter_covers_answered": sp["meter_covers_answered"],
                            "split_summary": {k: (sp["summary"] or {}).get(k) for k in
                                              ("attempted_calls", "answered_calls", "sends", "prompt_tokens",
                                               "generated_tokens", "invalid_proposals")},
                            "split_reservation": sp["reservation"], "split_meter": sp["meter_sent"],
                            "split_guard": sp["guard_requests"], "split_limits": sp["limits_counts"]})
    assert div is not None or item == "option_b.option_b_responses", item


def test_dropping_the_reservation_changes_the_arm_ending(tmp_path, mixed_full):
    # pause right before the call whose response is lost (index 8 = position 9). Uninterrupted, the slack
    # left by 9 cheap answered calls admits the retry and the arm completes. A fresh reservation has no
    # slack (spent + WORST * 80 > budget after one open send), so the same retry is refused: RefusedRetry,
    # i.e. INFRASTRUCTURE_STOP/transport_loss. Nothing raises at the resume; only the ending differs.
    sp = split(tmp_path, "drop", MIXED, [9], drop_at_resume=["reservation"], lose=MIXED_LOSE)
    record("drop_reservation_ending", {"full_ended": mixed_full["ended"], "split_ended": sp["ended"],
                                       "full_reservation": mixed_full["reservation"],
                                       "split_reservation": sp["reservation"],
                                       "first_divergence": first_divergence(mixed_full, sp)})
    assert mixed_full["ended"] is None and mixed_full["summary"]["retries"] == 1
    assert sp["ended"] is not None and sp["ended"]["type"] == "RefusedRetry" and sp["ended"]["index"] == 8


# ------------------------------------------------------------------------------------------- refusals

def test_checkpoint_refused_inside_a_call(tmp_path):
    out = drive(tmp_path, "open", {"mode": "full", "calls": MIXED, "stop": 5, "ckpt": str(tmp_path / "c.json"),
                                   "force_open_send": True})
    assert out["status"] == "refused" and "open send" in out["reason"]
    assert not (tmp_path / "c.json").exists()


def test_tampered_or_misplaced_checkpoint_refused(tmp_path):
    ckpt = tmp_path / "c.json"
    first = drive(tmp_path, "seg0", {"mode": "full", "calls": MIXED, "stop": 6, "ckpt": str(ckpt)})
    assert first["status"] == "paused"
    wrong = drive(tmp_path, "wrongpos", {"mode": "resume", "calls": MIXED, "start": 7, "ckpt": str(ckpt)})
    assert wrong["status"] == "refused" and "position" in wrong["reason"]
    doc = json.loads(ckpt.read_text())
    doc["state"]["reservation"]["spent_ns"] = 0
    ckpt.write_text(json.dumps(doc))
    bad = drive(tmp_path, "tampered", {"mode": "resume", "calls": MIXED, "start": 6, "ckpt": str(ckpt)})
    assert bad["status"] == "refused" and "digest" in bad["reason"]
