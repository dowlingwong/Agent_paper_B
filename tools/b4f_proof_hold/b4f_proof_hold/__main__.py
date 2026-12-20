"""§4F containment proof hold service (compute/20261219-75 add. 92 item 3, add. 105).

The proof job's only lane service. It holds a minimal, cleared GPU context on the bound card until the
enabled containment path ends the job tree at F (Science proof standard: a minimal cleared GPU context
surviving until F, with TERM-resistant descendants, re-sessioned orphans and a workload failure).

Started by ``b4f_lane_services`` inside the lease as ``<venv python> -B -m b4f_proof_hold --port P
--record FILE`` with ``CUDA_VISIBLE_DEVICES`` = the bound UUID:

1. CUDA initialisation on the bound card (on Ada, driver 545; the first step of the first proof). Any
   failure writes the record with the error and exits 2 before readiness: the lane start fails, the lease
   is removed, and the proof is a STOP.
2. A 1 MiB tensor is written, synchronised, read back and checked, then zeroed and freed and the cache
   emptied; the context stays open (``memory_allocated`` 0 recorded).
3. The hostile tree, none of which touches the GPU: a TERM-ignoring child with a TERM-ignoring grandchild,
   a double-fork + ``setsid`` daemon (a re-sessioned orphan), and a workload child that fails (exit 3)
   after 2 s. The service itself ignores SIGTERM (only SIGKILL or ``cgroup.kill`` ends it).
4. Readiness: ``GET /ready`` on 127.0.0.1:P answers 200 with the record; then the service holds.

The record (JSON, atomic) carries the CUDA facts, the timestamps and the pid/start of every process it
started, so the proof receipt can show that each one is gone after settlement.
"""
from __future__ import annotations

import argparse
import http.server
import json
import os
import signal
import subprocess
import sys
import threading
import time

CHILD = (
    "import os, signal, subprocess, sys, time\n"
    "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
    "g = subprocess.Popen([sys.executable, '-c', 'import signal, time\\n"
    "signal.signal(signal.SIGTERM, signal.SIG_IGN)\\ntime.sleep(10**7)'])\n"
    "sys.stdout.write('%d %d\\n' % (os.getpid(), g.pid)); sys.stdout.flush()\n"
    "time.sleep(10**7)\n"
)
DAEMON = (
    "import os, signal, sys, time\n"
    "r, w = os.pipe()\n"
    "if os.fork() == 0:\n"
    "    os.setsid()\n"
    "    if os.fork() == 0:\n"
    "        signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
    "        os.write(w, b'%d %d\\n' % (os.getpid(), os.getsid(0)))\n"
    "        n = os.open(os.devnull, os.O_RDWR)\n"
    "        for fd in (0, 1, 2, w):\n"
    "            os.dup2(n, fd)\n"
    "        time.sleep(10**7)\n"
    "    os._exit(0)\n"
    "os.close(w)\n"
    "sys.stdout.write(os.read(r, 64).decode()); sys.stdout.flush()\n"
    "os._exit(0)\n"
)
FAILING = "import sys, time\ntime.sleep(2)\nsys.exit(3)\n"


def _write(path: str, rec: dict) -> None:
    tmp = f"{path}.tmp"
    with open(tmp, "w") as fh:
        json.dump(rec, fh, sort_keys=True, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def _start_identity(pid: int) -> str | None:
    try:
        with open(f"/proc/{pid}/stat") as fh:
            return fh.read().rsplit(")", 1)[1].split()[19]
    except (OSError, IndexError):
        return None


def cuda_hold(torch) -> dict:
    """Steps 1-2: initialise CUDA on the only visible card, verify a write/read, clear, keep the context."""
    t = time.time()
    if not torch.cuda.is_available():
        raise RuntimeError("torch.cuda.is_available() is False")
    n = torch.cuda.device_count()
    if n != 1:
        raise RuntimeError(f"expected exactly one visible card, saw {n}")
    torch.cuda.init()
    dev = torch.device("cuda", 0)
    props = torch.cuda.get_device_properties(dev)
    x = torch.arange(1 << 18, dtype=torch.float32, device=dev)  # 1 MiB
    torch.cuda.synchronize(dev)
    ok = bool((x.sum() == float((1 << 18) * ((1 << 18) - 1) // 2)).item())
    if not ok:
        raise RuntimeError("the device write/read check failed")
    x.zero_()
    torch.cuda.synchronize(dev)
    del x
    torch.cuda.empty_cache()
    return {"cuda_ok": True, "init_s": round(time.time() - t, 3), "torch": torch.__version__,
            "cuda_runtime": torch.version.cuda, "device_name": props.name,
            "device_uuid": str(getattr(props, "uuid", "")), "total_memory": int(props.total_memory),
            "capability": list(torch.cuda.get_device_capability(dev)),
            "memory_allocated_after_clear": int(torch.cuda.memory_allocated(dev)),
            "memory_reserved_after_clear": int(torch.cuda.memory_reserved(dev))}


def hostile_tree() -> dict:
    """Step 3: TERM-ignoring child + grandchild, re-sessioned daemon, failing workload child."""
    out: dict = {}
    child = subprocess.Popen([sys.executable, "-c", CHILD], stdout=subprocess.PIPE, text=True)
    pid, gpid = (int(v) for v in child.stdout.readline().split())
    out["child"], out["grandchild"] = pid, gpid
    d = subprocess.run([sys.executable, "-c", DAEMON], stdout=subprocess.PIPE, text=True, timeout=30)
    dpid, dsid = (int(v) for v in d.stdout.split())
    out["daemon"], out["daemon_sid"] = dpid, dsid
    fail = subprocess.Popen([sys.executable, "-c", FAILING])
    out["failing_workload"] = fail.pid
    out["identities"] = {k: _start_identity(v) for k, v in out.items() if k != "daemon_sid"}
    out["_failing_proc"] = fail
    return out


def serve(port: int, record: dict) -> http.server.ThreadingHTTPServer:
    body = json.dumps(record, sort_keys=True).encode()

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            code = 200 if self.path == "/ready" else 404
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body) if code == 200 else 0))
            self.end_headers()
            if code == 200:
                self.wfile.write(body)

        def log_message(self, *a):  # quiet
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--record", required=True)
    a = ap.parse_args(argv)
    signal.signal(signal.SIGTERM, signal.SIG_IGN)  # TERM-resistant; SIGKILL / cgroup.kill only
    rec: dict = {"schema": "b4f_proof_hold/v1", "pid": os.getpid(), "start": _start_identity(os.getpid()),
                 "sid": os.getsid(0), "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
                 "python": sys.version.split()[0], "started_at": time.time()}
    _write(a.record, rec)
    try:
        import torch
        rec.update(cuda_hold(torch))
    except BaseException as exc:  # noqa: BLE001 - recorded; no readiness, the lane start fails
        rec.update(cuda_ok=False, error=f"{type(exc).__name__}: {exc}", failed_at=time.time())
        _write(a.record, rec)
        return 2
    rec["context_at"] = time.time()
    tree = hostile_tree()
    fail = tree.pop("_failing_proc")
    rec["tree"] = tree
    srv = serve(a.port, rec)
    rec["ready_at"] = time.time()
    _write(a.record, rec)
    rc = fail.wait()
    rec["failing_workload_rc"], rec["failing_workload_ended_at"] = rc, time.time()
    _write(a.record, rec)
    try:
        while True:  # hold the context until the enabled path ends the tree
            time.sleep(3600)
    finally:
        srv.shutdown()


if __name__ == "__main__":
    sys.exit(main())
