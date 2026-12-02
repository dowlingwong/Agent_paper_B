#!/usr/bin/env python3
"""Supervise the Paper C digits E2 Mac two-hop route.

Owns only the two ``ssh`` forward children of this route:

* Mac ``-L 127.0.0.1:<port>`` to the Ada proposer loopback port;
* deepthought2 ``-R 127.0.0.1:<port>`` back to the Mac loopback port.

A failed hop is restarted under the same owner; both loopback legs are probed
again before the route is called ready.  Persistent failure inside the bounded
20-second window publishes ``revoked`` and exits 3.  When ``--identity`` binds
the Ada-side proposer, the supervisor also re-attests its PID/start ticks, GPU
UUID, lease and pinned-runtime file identities, and can publish that state to
deepthought2 for the watcher.  It never touches another process.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shlex
import signal
import subprocess
import sys
import time

# Make the checkout importable when run directly from paperC/scripts.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from paperc import e2_route as route  # noqa: E402


def probe(base_url: str, model: str) -> None:
    route.check_model(base_url, model)


# Remote one-shot programs are sent on stdin as ``python3 -`` with their inputs
# as separate argv entries.  Nothing from the identity is interpolated into the
# program text, so spaces, quotes and newlines cannot change what the remote
# shell runs.
REMOTE_PROBE_SCRIPT = r"""
import json, sys, urllib.request
port = int(sys.argv[1])
model = sys.argv[2]
body = json.load(urllib.request.urlopen(
    f"http://127.0.0.1:{port}/v1/models", timeout=3))
models = [item.get("id") for item in body.get("data", [])]
assert models == [model], models
"""

ADA_IDENTITY_SCRIPT = r"""
import json, os, subprocess, sys
pid = int(sys.argv[1])
lease = sys.argv[2]
gguf = sys.argv[3]
server = sys.argv[4]
try:
    stat = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()
    state, fields = stat[0], stat[1:]
    started = int(fields[18])
except OSError:
    state, started = "X", None
gpu = None
try:
    out = subprocess.check_output(
        ["nvidia-smi", "--query-compute-apps=pid,gpu_uuid", "--format=csv,noheader"],
        text=True)
    for line in out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 2 and parts[0] == str(pid):
            gpu = parts[1]
except Exception:
    pass
lease_held = False
if os.path.exists(lease):
    try:
        lease_held = subprocess.run(
            ["flock", "-n", lease, "true"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0
    except OSError:
        lease_held = False
def ident(path):
    st = os.stat(path)
    return {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "inode": st.st_ino}
print(json.dumps({"server_pid": pid, "server_process_started": started,
                  "server_state": state, "gpu_uuid": gpu, "lease_held": lease_held,
                  "gguf_identity": ident(gguf), "server_identity": ident(server)}))
"""


def _ssh_python(host: str, user: str, script: str, argv: list[str],
                timeout: int = 15) -> subprocess.CompletedProcess:
    """Run ``python3 -`` on the remote host with shell-quoted argv entries."""
    command = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
               f"{user}@{host}", "python3", "-"]
    command.extend(shlex.quote(str(value)) for value in argv)
    return subprocess.run(command, input=script, text=True, capture_output=True,
                          check=True, timeout=timeout)


def remote_probe(host: str, user: str, port: int, model: str, timeout: int = 5) -> None:
    _ssh_python(host, user, REMOTE_PROBE_SCRIPT, [port, model],
                timeout=timeout + 5)


def ada_identity_probe(user: str, host: str, server_pid: int, lease_path: str,
                       gguf_path: str, server_path: str) -> dict:
    """Read the bound Ada-side identity over ssh; metadata only."""
    result = _ssh_python(
        host, user, ADA_IDENTITY_SCRIPT,
        [int(server_pid), lease_path, gguf_path, server_path], timeout=15)
    return json.loads(result.stdout)


def remote_state_publish(host: str, user: str, path: str):
    def publish(value: dict) -> None:
        raw = json.dumps(value, sort_keys=True, indent=1) + "\n"
        tmp = path + ".tmp"
        command = f"cat > {shlex.quote(tmp)} && mv {shlex.quote(tmp)} {shlex.quote(path)}"
        subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
                        f"{user}@{host}", command], input=raw, text=True,
                       check=True, timeout=10)
    return publish


def main() -> int:
    cli = argparse.ArgumentParser()
    cli.add_argument("--local-port", type=int, default=18095)
    cli.add_argument("--remote-port", type=int, default=18095)
    cli.add_argument("--ada-host", default="ucrtasl")
    cli.add_argument("--ada-user", default="zli538")
    cli.add_argument("--ada-port", type=int, default=18095)
    cli.add_argument("--deepthought-host", default="deepthought2.etp.kit.edu")
    cli.add_argument("--deepthought-user", default="dwong")
    cli.add_argument("--model", default=route.DEFAULT_MODEL)
    cli.add_argument("--base-url", default="http://127.0.0.1:18095/v1")
    cli.add_argument("--state", type=Path, required=True)
    cli.add_argument("--log", type=Path)
    cli.add_argument("--restart-delay", type=float, default=1.0)
    cli.add_argument("--check-interval", type=float, default=2.0)
    cli.add_argument("--deadline", type=float, default=20.0)
    cli.add_argument("--settle", type=float, default=2.0)
    cli.add_argument("--verify-attempts", type=int, default=3)
    cli.add_argument("--identity", type=Path,
                     help="expected Ada-side identity JSON; the canonical admission file "
                          "(server_pid, server_process_started, lease_path, ...) is accepted")
    cli.add_argument("--remote-state", default="",
                     help="path on deepthought2 where the supervisor publishes identity state; "
                          "defaults to the identity's supervisor_state_path")
    cli.add_argument("--server-pid", type=int, default=None,
                     help="override the identity's Ada proposer PID")
    cli.add_argument("--lease-path", default=None,
                     help="override the identity's Ada GPU lease path")
    cli.add_argument("--gguf-path", default=None,
                     help="override the Ada GGUF path (else identity field, else Ada default)")
    cli.add_argument("--server-path", default=None,
                     help="override the Ada server path (else identity field, else Ada default)")
    cli.add_argument("--allow-no-identity", action="store_true",
                     help="engineering fixture only: run without an Ada identity probe")
    cli.add_argument("--no-caffeinate", action="store_true")
    args = cli.parse_args()

    commands = route.ssh_forward_commands(
        local_port=args.local_port, ada_host=args.ada_host, ada_user=args.ada_user,
        ada_port=args.ada_port, deepthought_host=args.deepthought_host,
        deepthought_user=args.deepthought_user, remote_port=args.remote_port)

    log = open(args.log, "ab", buffering=0) if args.log else subprocess.DEVNULL

    def spawn(cmd):
        return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)

    expected = None
    probe_identity = None
    remote_state = args.remote_state
    if args.identity is not None:
        try:
            expected, remote_state = route.resolve_supervisor_identity(
                json.loads(args.identity.read_text()),
                server_pid=args.server_pid, lease_path=args.lease_path,
                gguf_path=args.gguf_path, server_path=args.server_path,
                remote_state=args.remote_state)
        except (OSError, TypeError, ValueError) as exc:
            print(f"STOP: {exc}", file=sys.stderr)
            return 2
        probe_identity = lambda: ada_identity_probe(
            args.ada_user, args.ada_host, expected["server_pid"],
            expected["lease_path"], expected["gguf_path"], expected["server_path"])
    elif not args.allow_no_identity:
        print("STOP: --identity is required for a real launch (or --allow-no-identity "
              "for an engineering fixture)", file=sys.stderr)
        return 2

    remote_publish = None
    if remote_state:
        remote_publish = remote_state_publish(args.deepthought_host, args.deepthought_user,
                                              remote_state)

    supervisor = route.HopSupervisor(
        local_cmd=commands["local"], remote_cmd=commands["remote"],
        local_probe=lambda: probe(args.base_url, args.model),
        remote_probe=lambda: remote_probe(args.deepthought_host, args.deepthought_user,
                                          args.remote_port, args.model),
        state_path=args.state, restart_delay_s=args.restart_delay,
        check_interval_s=args.check_interval, deadline_s=args.deadline,
        settle_s=args.settle, verify_attempts=args.verify_attempts,
        identity_probe=probe_identity, expected_identity=expected,
        remote_publish=remote_publish,
        monotonic=time.monotonic, sleep=time.sleep, spawn=spawn)

    caffeinate = None
    if sys.platform == "darwin" and not args.no_caffeinate:
        caffeinate = subprocess.Popen(["caffeinate", "-dimsu", "-w", str(os.getpid())])

    def stop(_signum=None, _frame=None):
        supervisor.stop_all()
        supervisor.publish("stopped", "supervisor stopped", kind=route.RESOURCE)
        if caffeinate is not None:
            caffeinate.terminate()
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        return supervisor.run()
    finally:
        if caffeinate is not None:
            caffeinate.terminate()


if __name__ == "__main__":
    raise SystemExit(main())
