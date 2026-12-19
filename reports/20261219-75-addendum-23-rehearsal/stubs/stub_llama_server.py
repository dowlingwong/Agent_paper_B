#!/usr/bin/env python3
"""CPU HTTP stub replacing the llama.cpp Gemma proposer server for the -75 addendum 23 rehearsal.
Speaks /health and /v1/chat/completions and binds with ThreadingHTTPServer/allow_reuse_address."""
import hashlib, json, signal, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PIN = "620d2225cc436ab0b001e3200e590e3b286ef9ab"
if "--version" in sys.argv:
    print("version: 11669 (620d2225cc436ab0b001e3200e590e3b286ef9ab) [rehearsal_cpu_stub]")
    sys.exit(0)


def argval(flag, default):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


HOST = argval("--host", "127.0.0.1")
PORT = int(argval("--port", "18097"))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, obj):
        raw = json.dumps(obj, sort_keys=True).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok", "version": "rehearsal_cpu_stub"})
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
        if self.path == "/v1/chat/completions":
            msgs = payload.get("messages") or []
            content = msgs[0].get("content", "") if msgs else ""
            seed = payload.get("seed")
            model = payload.get("model", "gemma4_31b")
            time.sleep(0.005)
            digest = hashlib.sha256(f"{model}|{seed}|{content}".encode()).hexdigest()
            completion = "STUB_PROPOSAL " + digest[:32]
            pt = max(1, len(content.split()))
            ct = len(completion.split())
            self._send(200, {
                "id": "chatcmpl-rehearsal-" + digest[:16],
                "object": "chat.completion",
                "model": model,
                "choices": [{"index": 0, "message": {"role": "assistant", "content": completion}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": pt, "completion_tokens": ct, "total_tokens": pt + ct},
            })
            return
        self._send(404, {"error": "not found"})


class Server(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    server = Server((HOST, PORT), Handler)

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
