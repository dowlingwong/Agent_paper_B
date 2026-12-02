#!/usr/bin/env python3
"""Supervise the Paper C digits E2 Mac two-hop route.

Owns only the two ``ssh`` forward children of this route:

* Mac ``-L 127.0.0.1:<port>`` to the Ada proposer loopback port;
* deepthought2 ``-R 127.0.0.1:<port>`` back to the Mac loopback port.

A failed hop is restarted under the same owner; both loopback legs are probed
again before the route is called ready.  Persistent failure inside the bounded
20-second window publishes ``revoked`` and exits 3.  The supervisor never
touches another process.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import urllib.request

# Make the checkout importable when run directly from paperC/scripts.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from paperc import e2_route as route  # noqa: E402


def probe(base_url: str, model: str) -> None:
    route.check_model(base_url, model)


def remote_probe(host: str, user: str, port: int, model: str, timeout: int = 5) -> None:
    script = (
        "import json,urllib.request;"
        f"b=json.load(urllib.request.urlopen('http://127.0.0.1:{port}/v1/models',timeout=3));"
        "m=[x.get('id') for x in b.get('data',[])];"
        f"assert m==[{json.dumps(model)}],m"
    )
    subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", f"ConnectTimeout={timeout}",
                    f"{user}@{host}", "python3 -c " + json.dumps(script)],
                   check=True, timeout=timeout + 5)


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
    cli.add_argument("--no-caffeinate", action="store_true")
    args = cli.parse_args()

    commands = route.ssh_forward_commands(
        local_port=args.local_port, ada_host=args.ada_host, ada_user=args.ada_user,
        ada_port=args.ada_port, deepthought_host=args.deepthought_host,
        deepthought_user=args.deepthought_user, remote_port=args.remote_port)

    log = open(args.log, "ab", buffering=0) if args.log else subprocess.DEVNULL

    def spawn(cmd):
        return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)

    supervisor = route.HopSupervisor(
        local_cmd=commands["local"], remote_cmd=commands["remote"],
        local_probe=lambda: probe(args.base_url, args.model),
        remote_probe=lambda: remote_probe(args.deepthought_host, args.deepthought_user,
                                          args.remote_port, args.model),
        state_path=args.state, restart_delay_s=args.restart_delay,
        check_interval_s=args.check_interval, deadline_s=args.deadline,
        monotonic=time.monotonic, sleep=time.sleep, spawn=spawn)

    caffeinate = None
    if sys.platform == "darwin" and not args.no_caffeinate:
        caffeinate = subprocess.Popen(["caffeinate", "-dimsu", "-w", str(os.getpid())])

    def stop(_signum=None, _frame=None):
        supervisor.stop_all()
        supervisor.publish("stopped", "supervisor stopped")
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
