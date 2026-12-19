#!/usr/bin/env python3
"""CPU HTTP stub replacing the A5 sidecar model server for the -75 addendum 23 full-sequence rehearsal.
Speaks the pinned r1/c3/serve.py HTTP protocol and binds with ThreadingHTTPServer/allow_reuse_address.
This is a rehearsal stub only: no model, torch, CUDA or placement check is exercised here."""
import hashlib, json, os, signal, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DIGEST = "a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e"
VERSION = "A5/c3_sidecar/v1/rehearsal_cpu_stub"
DEFAULT_ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(".")
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 18098
PLACEMENT = Path(sys.argv[3]) if len(sys.argv) > 3 else DEFAULT_ROOT / "placement.json"
FAULT_MARKER = os.environ.get("PBC_REHEARSAL_FAULT_ONCE", "")
LOCK = threading.Lock()
REQUESTS = []


def save_placement():
    rec = {
        "schema": "pbc_4f_a100_sidecar_placement/v2",
        "stub": True,
        "stub_note": "CPU rehearsal sidecar stub; model placement/profiler not exercised here",
        "pid": os.getpid(),
        "serving": {"profiler_used": False, "stub": True},
        "environment": {"cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES"),
                        "main_thread_ident": threading.get_ident()},
        "placement_check": {"stub": True},
        "requests": list(REQUESTS),
        "errors": [],
    }
    tmp = PLACEMENT.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")
    tmp.replace(PLACEMENT)


def probs_for(row):
    key = json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
    raw = hashlib.sha256(b"pbc75_rehearsal_sidecar|" + key).digest()
    vals = [1 + int.from_bytes(raw[i * 2:i * 2 + 2], "big") for i in range(12)]
    s = float(sum(vals))
    return [v / s for v in vals]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="application/json"):
        raw = body if isinstance(body, bytes) else json.dumps(body, sort_keys=True).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok", "version": VERSION, "digest": DIGEST})
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(n)
        try:
            payload = json.loads(raw.decode())
        except Exception:
            self._send(400, {"error": "bad json"})
            return
        if self.path == "/forecast":
            with LOCK:
                idx = len(REQUESTS) + 1
                rec = {"index": idx, "thread_ident": threading.get_ident(), "path": self.path, "status": None}
                REQUESTS.append(rec)
                save_placement()
            inject = False
            if FAULT_MARKER:
                try:
                    fd = os.open(FAULT_MARKER, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
                    os.write(fd, b"injected\n")
                    os.close(fd)
                    inject = True
                except FileExistsError:
                    inject = False
            if inject:
                rec["status"] = 500
                rec["injected_non200"] = True
                save_placement()
                self._send(500, b"STUB_INJECTED_NON200_FAULT sidecar rehearsal", "text/plain")
                return
            row = payload.get("row", payload)
            t0 = time.perf_counter()
            time.sleep(0.003)
            p = probs_for(row)
            compute_s = time.perf_counter() - t0
            rec["status"] = 200
            save_placement()
            self._send(200, {"probs": p, "version": VERSION, "digest": DIGEST, "compute_s": compute_s})
            return
        self._send(404, {"error": "not found"})


class Server(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    server = Server(("127.0.0.1", PORT), Handler)
    save_placement()

    def stop(*args):
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        server.serve_forever(poll_interval=0.1)
    except SystemExit:
        pass
    finally:
        try:
            server.server_close()
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
