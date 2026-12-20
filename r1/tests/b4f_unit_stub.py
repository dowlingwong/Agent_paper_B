"""Stand-in unit process for the add. 128 controller tests (CPU only; loopback only; no launch).

``python -B -m r1.tests.b4f_unit_stub <controller_root> <campaign_id> <mode> [<port>]`` writes the unit
journal through the real ``b4f_controller.UnitLink`` exactly as ``B4FUnitRunner(controller_link=...)`` does,
and fails in the way ``mode`` names (a hard kill of itself, a hung loopback request that ignores SIGTERM,
a torn journal write, a unit stop inside the audit, an isolated sidecar fallback STOP).
"""
from __future__ import annotations

import hashlib
import json
import os
import signal
import sys
import time
import urllib.request
from pathlib import Path

from r1.c3 import b4f_controller as BC

ARMS = ("K", "P", "L", "X")
FITS = 50


def _digest(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def settlement_doc(cid: str, attempt: str, *, status: str, seals: dict, stop_reason=None,
                   audit_start_sha256: str | None = "a" * 64, invalid_arms=()) -> dict:
    return {"unit_id": cid, "status": status, "charged_card_seconds": 12.5,
            "evidence": {"attempt_id": attempt, "audit_start_sha256": audit_start_sha256,
                         "terminal_seals": dict(seals), "completed_arms": [], "invalid_arms": list(invalid_arms),
                         "error": None, "stop_reason": stop_reason, "first_stop_reason": stop_reason}}


def _die() -> None:
    os.kill(os.getpid(), signal.SIGKILL)
    time.sleep(60)


def main(argv: list[str]) -> int:
    root, cid, mode = Path(argv[0]), argv[1], argv[2]
    attempt = cid + "__a01"
    link = BC.UnitLink(root / "starts" / cid, unit_id=cid, attempt_id=attempt)
    link.begin(list(ARMS))
    if mode == "guard_hung":
        # add. 129: a live unit holding a real durable B4FBudgetGuard admission (heartbeating its dead-man)
        # that hangs ignoring SIGTERM; the controller must cut, kill, release and settle the guard.
        import threading
        from r1.c3 import b4f_guards as G
        guard = G.B4FBudgetGuard(argv[3], deadman_primary_release=lambda u, r: {"released": True},
                                 deadman_fallback_release=lambda u, r: {"released": True})
        guard.admit(cid, ["GPU-stub"], time.monotonic())

        def beat():
            while True:
                guard.deadman.heartbeat()
                time.sleep(0.5)
        threading.Thread(target=beat, daemon=True).start()
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        while True:
            time.sleep(0.2)
    seals = {}
    invalid = []
    for i, arm in enumerate(ARMS):
        if mode == "term_ignoring_child" and i == 1:
            # add. 129: the leader dies on SIGTERM (default), its child in the same process group ignores it
            # (e.g. a training subprocess); only a confirmed-empty group with KILL escalation ends the child.
            import subprocess
            child = subprocess.Popen([sys.executable, "-c",
                                      "import signal, time\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
                                      "while True:\n    time.sleep(0.2)\n"])
            (root / "child.pid").write_text(str(child.pid))
            while True:
                time.sleep(0.2)
        if mode == "hung_request" and i == 1:
            # A proposer request to a loopback server that accepts and never answers; SIGTERM is ignored,
            # so only the controller's SIGKILL of the process group ends it.
            signal.signal(signal.SIGTERM, signal.SIG_IGN)
            urllib.request.urlopen(f"http://127.0.0.1:{argv[3]}/v1/chat/completions", data=b"{}")
            return 3
        if mode == "isolated_K_fallback" and arm == "K":
            link.arm_seal(arm, _digest({"arm": arm, "stop": "fallback"}), status="STOP",
                          stop_class="fallback_stop", eligible=False)
            link.arm_incident(arm, "sidecar_fallback_stop", status="STOP", stop_class="fallback_stop")
            invalid.append(f"b4f:{arm}:{cid}")
            continue
        seals[arm] = _digest({"arm": arm, "cid": cid})
        link.arm_seal(arm, seals[arm], status="COMPLETE", stop_class=None, eligible=True)
        if mode == "sigkill_after_seals" and i == 1:
            _die()
        if mode == "torn_write" and i == 1:
            with open(link.log.path, "ab") as fh:
                fh.write(b'{"schema":"b4f_durable_log/v1","log":"b4f_unit","seq":')
                fh.flush()
                os.fsync(fh.fileno())
            _die()
    link.audit_begin()
    for fit in range(1, FITS + 1):
        if mode == "stop_inside_audit" and fit == 20:
            link.unit_stop("budget_stop_held_card_seconds_deadline")
            link.unit_stop("budget_stop_independent_deadman_release")  # later cause: an incident, no overwrite
        if mode == "sigkill_mid_audit" and fit == 10:
            _die()
        link.audit_fit(fit)
    link.audit_complete("a" * 64, fits=FITS)
    if mode == "sigkill_before_settlement":
        _die()
    status, stop = "complete", None
    if mode == "stop_inside_audit":
        status, stop = "stopped", "held_card_seconds_deadline"
    if mode == "isolated_K_fallback":
        status = "interrupted"
    link.settlement(settlement_doc(cid, attempt, status=status, seals=seals, stop_reason=stop,
                                   invalid_arms=invalid))
    if mode == "sigkill_after_settlement":
        _die()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
