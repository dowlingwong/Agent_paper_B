"""One D.3c A5 service, invoked only by the approved smoke driver under its leases."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import threading

HARNESS = "100dd560a3819853aebe2d366eca581e0bd3014a"
GPU = "GPU-4d623e76-7587-ee15-a633-46f60d220d94"
LEASE = "/home/dowling/r1_locks/gpu0.lock"
MANIFEST = "8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd"
PROC = Path("/proc")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def pinned(path, expected):
    raw = Path(path).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, f"pin mismatch: {path}")
    return raw


def check_lease(parent):
    require(parent > 1 and parent == os.getppid(), "driver exited")
    lease = Path(LEASE)
    info = lease.stat()
    proc = PROC / str(parent)
    for fd in (proc / "fd").iterdir():
        try:
            if os.readlink(fd) != LEASE or not os.path.samestat(info, fd.stat()):
                continue
        except FileNotFoundError:
            continue
        for line in (proc / "fdinfo" / fd.name).read_text().splitlines():
            row = line.split()
            if (len(row) == 9 and row[0] == "lock:" and row[-2:] == ["0", "EOF"]
                    and row[2:6] == ["FLOCK", "ADVISORY", "WRITE", str(parent)]):
                major, minor, inode = row[6].split(":")
                if (int(major, 16), int(minor, 16), int(inode)) == (
                        os.major(info.st_dev), os.minor(info.st_dev), info.st_ino):
                    return
    raise ValueError("driver GPU lease not verified")


def admit(placement, worker, parent):
    require(os.environ.get("CUDA_VISIBLE_DEVICES") == GPU and
            placement["schema"] == "r1_d3c_sidecar_request/v1" and
            placement["host"] == worker["host"] == socket.gethostname() and
            placement["mode"] == "beside_worker" and placement["lease_path"] == LEASE and
            worker["gpu_uuid"] == placement["worker_gpu_uuid"] == placement["sidecar_gpu_uuid"]
            == placement["endpoint_gpu_uuid"] == GPU, "wrong Q6(a) placement")
    require(type(placement["max_foreign_processes"]) is int and
            placement["max_foreign_processes"] == 0, "foreign occupancy forbidden")
    terms = [placement[k] for k in ("required_worker_mib", "required_sidecar_mib", "headroom_mib")]
    require(all(type(x) is int and x > 0 for x in terms)
            and terms[0] >= worker["required_mib"], "invalid reserves")
    check_lease(parent)

    def query(fields):
        return subprocess.check_output(["nvidia-smi", "-i", GPU, "--query-" + fields,
                                        "--format=csv,noheader,nounits"], text=True).strip()

    row = query("gpu=uuid,memory.total,memory.free")
    uuid, total, free = map(str.strip, row.split(","))
    require(uuid == GPU and int(total) >= int(free) >= sum(terms), "GPU memory or UUID")
    require(not query("compute-apps=gpu_uuid,pid,used_memory"), "occupied GPU")
    return dict(free_mib=int(free), total_mib=int(total), reserves_mib=terms, foreign_processes=0)


def verify(args, command):
    spec = json.loads(args.launch.read_bytes())
    require(spec["schema"] == "r1_d3c_launch/v1" and spec["stage"] == "d3c_smoke"
            and re.fullmatch(r"[0-9a-f]{40}", str(spec["paper_commit"]))
            and spec["harness_commit"] == HARNESS, "wrong launch")
    pins = spec["pins"]
    pinned(__file__, pins["sidecar"])
    runtime = json.loads(pinned(args.runtime, spec["notes"]["smoke_runtime_sha256"]))
    require(runtime["schema"] == "d3c_smoke_runtime/v1" and runtime["sidecar_command"] == command
            and Path(runtime["sidecar_runtime_path"]) == Path(__file__).resolve()
            and LEASE in runtime["lease_paths"], "runtime mismatch")
    require(re.fullmatch("[0-9a-f]{64}", args.owner) and int(args.owner, 16)
            and args.record.is_absolute(), "invalid ownership")
    require(1024 <= args.port <= 65535 and runtime["sidecar_url"] == f"http://127.0.0.1:{args.port}",
            "wrong port")
    manifest = json.loads(pinned(runtime["a5_manifest_path"], MANIFEST))
    arms = manifest["arms_frozen_record"]
    require(pins["arms_frozen_record"] == arms["sha256"] and
            pins["a5_model"] == manifest["a5"]["composite_digest"]
            == runtime["placement"]["deployment_digest"], "launch deployment mismatch")
    pinned(runtime["arms_record_path"], arms["sha256"])
    pinned(runtime["a5_host_config"], manifest["a5"]["host_config_sha256"])
    for name, sha in manifest["code"].items():
        pinned(args.paper / name, sha)
    return spec, runtime


def run(args, command, spec, runtime, module, stopped):
    parent = os.getppid()
    require(module.REPO_ROOT == args.paper.resolve(), "wrong import root")
    deployment = module.bind_d3c_a5(
        runtime["arms_record_path"], spec["pins"]["arms_frozen_record"], runtime["a5_artifacts"],
        base=runtime["a5_base"], host_config=runtime["a5_host_config"],
        manifest_path=runtime["a5_manifest_path"])
    require(deployment.digest == spec["pins"]["a5_model"], "deployment drift")
    with socket.socket() as test:
        test.bind(("127.0.0.1", args.port))
    admission = admit(runtime["placement"], spec["worker"], parent)
    record = dict(schema="d3c_sidecar_intent/v1", owner=args.owner, pid=os.getpid(), parent=parent,
                  gpu_uuid=GPU, command=command, port=args.port, deployment=deployment.digest,
                  launcher=spec["pins"]["sidecar"], admission=admission)
    with args.record.open("x") as stream:
        json.dump(record, stream, sort_keys=True, allow_nan=False)
        stream.flush()
        os.fsync(stream.fileno())
    service = module.serve(deployment)
    try:
        require(service.digest == deployment.digest, "service digest mismatch")
        url = service.start("127.0.0.1", args.port)
        require(url == runtime["sidecar_url"], "endpoint mismatch")
        module.check_health(deployment, url)
        while not stopped.wait(0.5):
            require(service.thread.is_alive() and os.getppid() == parent, "lost listener or parent")
    finally:
        service.stop()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("launch", "runtime", "paper", "record"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--port", type=int, required=True)
    args = parser.parse_args()
    require(sys.flags.isolated and sys.dont_write_bytecode, "invoke with -I -B")
    spec, runtime = verify(args, sys.orig_argv)
    paper = args.paper.resolve(strict=True)
    harness = Path(runtime["harness_root"]).resolve(strict=True)
    for root, commit in ((paper, spec["paper_commit"]), (harness, HARNESS)):
        require(subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"],
                                        text=True).strip() == commit, "wrong launch checkout")
        require(not subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"]),
                "dirty launch checkout")
        require(not args.record.resolve().is_relative_to(root), "record inside checkout")
    os.environ["AR_HARNESS_ROOT"] = str(harness)
    os.environ["PYTHONPATH"] = str(paper)
    sys.path.insert(0, str(paper))
    from r1.c3 import d3c_sidecar
    stopped = threading.Event()
    signal.signal(signal.SIGINT, lambda *_: stopped.set())
    run(args, sys.orig_argv, spec, runtime, d3c_sidecar, stopped)


if __name__ == "__main__":
    main()
