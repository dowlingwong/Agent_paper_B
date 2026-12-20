"""§4F W2 CPU runs, part (f) core: limit evaluation L1-L10 from durable records (compute/20261219-75 add. 149).
INACTIVE: nothing on any launch path imports this module, and nothing here runs a job or contacts a host.

Input is what the recorder (part (c)), the hold's responsive member (part (a)) and the deployed settlement write.
Each record is a dict:

* ``clock``   {sched_mono, rt1, raw, mono, boot, rt2}: one tight sample; skew = rt2 - rt1
* ``adjtimex`` {mono, status}: read-only adjtimex(modes=0)
* ``exit``    {pid, start, last_alive_mono, exit_mono, exit_rt}: pidfd interval of one hold member
* ``ctxt``    {pid, mono, voluntary}: voluntary_ctxt_switches of the enabled path's process
* ``lease``   {mono, present, inode, digest}: the CPU lease entry (DESIGN_149 section 1.6)
* acks        {member, si_pid, rt, mono}: responsive members only (sigwaitinfo)

Each limit evaluates to PASS, FAIL or INCONCLUSIVE. A step, missing critical evidence or unresolved precision
gives INCONCLUSIVE, which never passes. Safety failures are kept whatever else holds. There is no retry.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any, Iterable

TOLERANCES_PATH = Path(__file__).with_name("b4f_w2_tolerances.json")
PASS, FAIL, INCONCLUSIVE = "PASS", "FAIL", "INCONCLUSIVE"


def load_tolerances(path: Path = TOLERANCES_PATH, digest: str | None = None) -> tuple[dict[str, Any], str]:
    raw = Path(path).read_bytes()
    d = hashlib.sha256(raw).hexdigest()
    if digest is not None and d != digest:
        raise ValueError("tolerance digest mismatch: the payload binds another file")
    tol = json.loads(raw)
    if tol.get("schema") != "b4f_w2_tolerances/v1" or tol.get("additive_grace_s") != 0.0:
        raise ValueError("tolerance schema mismatch")
    return tol, d


def _p99(xs: list[float]) -> float:
    s = sorted(xs)
    return s[min(len(s) - 1, math.ceil(0.99 * len(s)) - 1)]


class _Clock:
    """Good samples, the anchor and REALTIME -> anchored-monotonic conversion with its error."""

    def __init__(self, samples: Iterable[dict[str, Any]], tol: dict[str, Any], F: float):
        self.all = sorted(samples, key=lambda s: s["mono"])
        lo, hi = tol["critical_window_s"]
        self.good, self.discarded, self.critical_discard = [], 0, False
        for s in self.all:
            if s["rt2"] - s["rt1"] > tol["clock_sample_skew_max_s"]:
                self.discarded += 1
                if F + lo <= (s["rt1"] + s["rt2"]) / 2 <= F + hi:
                    self.critical_discard = True
            else:
                self.good.append(s)

    @staticmethod
    def rt(s: dict[str, Any]) -> float:
        return (s["rt1"] + s["rt2"]) / 2

    def nearest(self, rt: float) -> dict[str, Any] | None:
        return min(self.good, key=lambda s: abs(self.rt(s) - rt)) if self.good else None

    def to_mono(self, rt: float) -> tuple[float, float] | None:
        s = self.nearest(rt)
        if s is None:
            return None
        return s["mono"] + (rt - self.rt(s)), abs(self.rt(s) - rt)

    def offsets(self) -> list[tuple[float, float]]:
        return [(s["mono"], self.rt(s) - s["raw"]) for s in self.good]


def evaluate(*, kind: str, plan: dict[str, Any], enabled: str, path_pid: int, settlements: dict[str, Any],
             records: list[dict[str, Any]], acks: list[dict[str, Any]], members: dict[str, dict[str, Any]],
             responsive: Iterable[str], release_events: int, tol: dict[str, Any]) -> dict[str, Any]:
    """All limits for one run. ``members`` maps member name -> {pid, start}. ``settlements`` maps path ->
    the durable ``settled.<path>.json`` dict (or is missing the key)."""
    t0, F = float(plan["t0"]), float(plan["F"])
    spec = tol[kind]
    by = lambda k: [r for r in records if r.get("kind") == k]  # noqa: E731
    clk = _Clock(by("clock"), tol, F)
    L: dict[str, dict[str, Any]] = {}
    safety: list[str] = []
    inconclusive_why: list[str] = []

    # precision gate: discarded samples (bounded sampling skew)
    frac = clk.discarded / max(1, len(clk.all))
    if not clk.good or frac > tol["discarded_fraction_max"] or clk.critical_discard:
        inconclusive_why.append(f"clock samples: {clk.discarded}/{len(clk.all)} discarded"
                                + (" (one inside the critical window)" if clk.critical_discard else ""))

    sett = settlements.get(enabled)
    other = [p for p in settlements if p != enabled]
    if other:
        safety.append(f"the disabled path settled: {other}")
    term_at = None if not sett else sett.get("termination", {}).get("term_at")

    # L1 TERM issuance (REALTIME, the deployed comparison)
    a, b = tol["term_issue_after_F_s"]
    if term_at is None:
        L["L1"] = {"v": INCONCLUSIVE, "why": "no settlement or no term_at"}
    else:
        d = term_at - F
        L["L1"] = {"v": PASS if a <= d <= b else FAIL, "term_minus_F": round(d, 6)}

    # L2 TERM elapsed on the anchored monotonic clock; RAW elapsed reported directly
    anchor = clk.to_mono(t0)
    if term_at is None or anchor is None:
        L["L2"] = {"v": INCONCLUSIVE, "why": "no anchor or no TERM"}
    else:
        tm = clk.to_mono(term_at)
        t0m, e0 = anchor
        el = tm[0] - t0m
        # conversion error: both samples' skew plus the largest unflagged offset change over the distances
        err = 2 * tol["clock_sample_skew_max_s"] + tol["drift_flag_per_s"] * (e0 + tm[1])
        lo, hi = spec["elapsed_term_s"]
        if max(e0, tm[1]) > 1.0:
            inconclusive_why.append("L2: no clock sample within 1 s of t0 or TERM")
        offs = clk.offsets()
        o0 = min(offs, key=lambda x: abs(x[0] - t0m))[1]
        ot = min(offs, key=lambda x: abs(x[0] - tm[0]))[1]
        raw_el = (term_at - t0) - (ot - o0)
        v = PASS if lo <= el <= hi else FAIL
        if v == PASS and (el - lo < err or hi - el < err):
            v = INCONCLUSIVE
        L["L2"] = {"v": v, "elapsed_mono_s": round(el, 6), "raw_elapsed_s": round(raw_el, 6),
                   "anchor_distance_s": round(e0, 6), "error_bound_s": round(err, 6)}

    # L3 responsive delivery: acknowledgements only from responsive members, sent by the enabled path
    resp = set(responsive)
    got = {x["member"]: x for x in acks}
    if set(got) - resp:
        safety.append(f"acknowledgement from a non-responsive member: {sorted(set(got) - resp)}")
    if term_at is None or set(resp) - set(got):
        L["L3"] = {"v": INCONCLUSIVE, "why": f"missing acknowledgements: {sorted(set(resp) - set(got))}"}
    else:
        lat = {m: got[m]["rt"] - term_at for m in resp}
        wrong = [m for m in resp if got[m].get("si_pid") != path_pid]
        if wrong:
            safety.append(f"TERM sent by a process other than the enabled path to {wrong}")
        ok = all(0.0 <= x <= tol["responsive_delivery_max_s"] for x in lat.values()) and not wrong
        L["L3"] = {"v": PASS if ok else FAIL, "latency_s": {m: round(x, 6) for m, x in lat.items()}}

    # L4 empty by F+5: the settlement's scans and every member's pidfd exit
    exits = {(r["pid"], r["start"]): r for r in by("exit")}
    lim = F + tol["empty_by_F_plus_s"]
    missing = [n for n, m in members.items() if (m["pid"], m["start"]) not in exits]
    late = [n for n, m in members.items() if (m["pid"], m["start"]) in exits
            and exits[(m["pid"], m["start"])]["exit_rt"] > lim]
    if late:
        safety.append(f"members alive after F+5: {late}")
    tr = (sett or {}).get("termination", {})
    scans_ok = bool(tr.get("empty")) and tr.get("empty_scans", 0) >= tol["empty_scans_min"] \
        and tr.get("confirmed_at", math.inf) <= lim
    if missing or not sett:
        L["L4"] = {"v": INCONCLUSIVE, "why": f"no exit evidence for {missing}" if missing else "no settlement"}
    else:
        L["L4"] = {"v": PASS if scans_ok and not late else FAIL, "confirmed_minus_F": tr.get("confirmed_at", math.inf) - F,
                   "late": late}

    # L5 exactly one durable settlement by F+21 (L6: no additive grace, the bounds are absolute)
    if not sett:
        safety.append("no settlement of the enabled path")
        L["L5"] = {"v": FAIL}
    else:
        L["L5"] = {"v": PASS if sett.get("settled_at", math.inf) <= F + tol["settled_by_F_plus_s"] and not other
                   else FAIL, "settled_minus_F": sett.get("settled_at", math.inf) - F}
    L["L6"] = {"v": PASS if tol["additive_grace_s"] == 0.0 else FAIL}

    # L7 recorder wake-up
    errs = [s["mono"] - s["sched_mono"] for s in clk.all]
    monos = [s["mono"] for s in clk.all]
    gaps = [b2 - a2 for a2, b2 in zip(monos, monos[1:])]
    if not errs:
        L["L7"] = {"v": INCONCLUSIVE, "why": "no samples"}
    else:
        ok = _p99(errs) <= tol["wakeup_p99_max_s"] and max(errs) <= tol["wakeup_max_s"] \
            and (max(gaps) if gaps else 0.0) <= tol["sample_gap_max_s"]
        L["L7"] = {"v": PASS if ok else FAIL, "p99": round(_p99(errs), 6), "max": round(max(errs), 6),
                   "max_gap": round(max(gaps) if gaps else 0.0, 6)}

    # L8 the enabled path itself woke in every window (independent of the recorder's own timing)
    cs = sorted((r for r in by("ctxt") if r.get("pid") == path_pid), key=lambda r: r["mono"])
    incs = [cs[i]["mono"] for i in range(1, len(cs)) if cs[i]["voluntary"] > cs[i - 1]["voluntary"]]
    f_mono = None if clk.to_mono(F) is None else clk.to_mono(F)[0]
    if len(cs) < 2 or f_mono is None:
        L["L8"] = {"v": INCONCLUSIVE, "why": "no context-switch evidence"}
    else:
        pts = [cs[0]["mono"]] + incs + [f_mono]
        worst = max((q - p for p, q in zip(pts, pts[1:])), default=math.inf)
        L["L8"] = {"v": PASS if worst <= tol["path_wake_window_s"] else FAIL, "max_no_wake_s": round(worst, 6)}

    # L9 drift: |change of REALTIME - RAW| and per-second flags; a step is INCONCLUSIVE
    offs = clk.offsets()
    flags, step = [], False
    for (m1, o1), (m2, o2) in zip(offs, offs[1:]):
        rate = abs(o2 - o1) / max(m2 - m1, 1e-9) if m2 > m1 else 0.0
        if rate > tol["drift_flag_per_s"]:
            flags.append(round(m2, 3))
        if rate > tol["step_per_s"]:
            step = True
    bits = tol["adjtimex_step_status_bits"]
    sts = [r["status"] for r in by("adjtimex")]
    if any(s & (bits["STA_INS"] | bits["STA_DEL"]) for s in sts) or \
            (sts and not (sts[0] & bits["STA_UNSYNC"]) and any(s & bits["STA_UNSYNC"] for s in sts)):
        step = True
    if not offs or not sts:
        L["L9"] = {"v": INCONCLUSIVE, "why": "no clock or no adjtimex evidence"}
    else:
        dmax = max(abs(o - offs[0][1]) for _, o in offs)
        v = INCONCLUSIVE if step else (PASS if dmax <= tol["drift_abs_max_s"] else FAIL)
        L["L9"] = {"v": v, "max_abs_offset_change_s": round(dmax, 6), "flagged": flags, "step": step}
        if step:
            inconclusive_why.append("clock step or leap/unsync status")

    # L10 lease ownership through attributed release (DESIGN_149 section 1.6)
    ls = sorted(by("lease"), key=lambda r: r["mono"])
    pres = [r for r in ls if r["present"]]
    if not ls:
        L["L10"] = {"v": INCONCLUSIVE, "why": "no lease evidence"}
    else:
        same = len({(r["inode"], r["digest"]) for r in pres}) == 1
        first_absent = next((i for i, r in enumerate(ls) if not r["present"]), None)
        back = first_absent is not None and any(r["present"] for r in ls[first_absent:])
        rel = (sett or {}).get("release", {})
        ok = same and not back and release_events == 1 and rel.get("claimed_by") == enabled and bool(rel.get("ok"))
        if not ok:
            safety.append("lease not held continuously or not released exactly once by the settlement")
        L["L10"] = {"v": PASS if ok else FAIL, "release_events": release_events}

    vals = [x["v"] for x in L.values()]
    if safety or FAIL in vals:
        overall = FAIL
    elif INCONCLUSIVE in vals or inconclusive_why:
        overall = INCONCLUSIVE
    else:
        overall = PASS
    return {"kind": kind, "enabled": enabled, "limits": L, "safety_failures": safety,
            "inconclusive": inconclusive_why, "overall": overall, "retry": False}
