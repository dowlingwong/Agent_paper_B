#!/usr/bin/env python3
import http.server, json, os, signal, stat, subprocess, sys, tempfile, threading, time
from pathlib import Path
C = Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch08")
ADD = C / "ADDENDUM_D3C_20261215I.md"
RUN = C / "run-launch-08.sh"
wrapper = RUN.read_text()
required = (
    "trap on_exit EXIT", "trap 'exit 130' INT", "trap 'exit 143' TERM", "trap 'exit 129' HUP",
    "local rc=$?", "exit \"$rc\"", "X-D3C-Release-Token", "$RELEASE_URL", "/release",
)
for token in required:
    assert token in wrapper, token
subprocess.check_call(["bash", "-n", str(RUN)])
tmp = Path(tempfile.mkdtemp(prefix="d3c-wrapper-trap-"))
token_value = "gate-a-dummy-release-token-not-secret"
(tmp / "token.txt").write_text(token_value + "\n")
(tmp / "token.txt").chmod(0o600)
received = []
class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *_a):
        return
    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        received.append({"path": self.path, "token": self.headers.get("X-D3C-Release-Token"),
                         "body": body.decode("utf-8", errors="replace")})
        payload = (json.dumps({"status": "RELEASED"}) + "\n").encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()
add_sha = __import__("hashlib").sha256(ADD.read_bytes()).hexdigest()

def test_copy(label, body):
    att = tmp / ("att-" + label)
    text = wrapper
    old_url = "http://100.106.74.51:8097/release"
    old_tok = "/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/d3c-proposer-release-token.launch08.txt"
    old_att = "ATT=$R/attempts/d3c-smoke-20261213b"
    assert old_url in text and old_tok in text and old_att in text
    text = text.replace(old_url, f"http://127.0.0.1:{port}/release")
    text = text.replace(old_tok, str(tmp / "token.txt"))
    text = text.replace(old_att, f"ATT={att}")
    start = text.index('cd "$PAPER" || exit 2')
    end = text.index('exit $RC', start) + len('exit $RC')
    text = text[:start] + body + text[end:]
    path = tmp / ("run-" + label + ".sh")
    path.write_text(text)
    path.chmod(0o755)
    return path

env = dict(os.environ); env["ADD_SHA"] = add_sha
cases = []
# normal driver exits 0 and 7
for rc in (0, 7):
    path = test_copy(f"rc{rc}", f'RC="{rc}"\necho "$RC" > "$ATT/launch-08.exit"\nexit "$RC"')
    proc = subprocess.run(["bash", str(path)], env=env, capture_output=True, text=True, timeout=30)
    assert proc.returncode == rc, (rc, proc.returncode, proc.stdout, proc.stderr)
    cases.append({"case": f"exit_rc_{rc}", "returncode": proc.returncode})
# signal TERM -> trap releases and exits 143
path = test_copy("sigterm", 'while true; do sleep 0.1; done')
proc = subprocess.Popen(["bash", str(path)], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
time.sleep(0.5)
proc.send_signal(signal.SIGTERM)
try:
    out, _ = proc.communicate(timeout=10)
except subprocess.TimeoutExpired:
    proc.kill(); out, _ = proc.communicate()
assert proc.returncode == 143, (proc.returncode, out)
cases.append({"case": "sigterm", "returncode": proc.returncode})
time.sleep(0.2)
assert len(received) == 3, received
assert all(row["path"] == "/release" and row["token"] == token_value for row in received), received
assert all(json.loads(row["body"]) == {} for row in received), received
result = {"schema": "d3c_gate_a_wrapper_trap/v1", "pass": True,
          "wrapper_sha256": __import__("hashlib").sha256(RUN.read_bytes()).hexdigest(),
          "static_tokens_verified": True, "bash_syntax_ok": True,
          "dynamic_cases": cases, "release_posts_received": len(received),
          "token_preserved_in_header": True, "driver_rc_preserved": True}
(C / "gate-a-wrapper-trap-08.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PASS wrapper trap static + bash -n + dummy dynamic (rc 0, rc 7, SIGTERM -> 143; 3 POST /release)")
