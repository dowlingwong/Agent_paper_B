import hashlib, json, subprocess, time
from pathlib import Path

R = Path("/data1/zli538/paperb_qwen4_20261206/exp3-r2")
spec = json.loads((R / "SPEC.json").read_bytes())
pre_path = R / "servers/preflight-pub-20261206.json"
pre = json.loads(pre_path.read_bytes())
env = json.loads((R / "servers/worker-environment-pub-20261206.json").read_bytes())
worker_uuid = env["worker_gpu"]["uuid"]
gpus = {}
for line in subprocess.check_output(["nvidia-smi", "--query-gpu=index,uuid", "--format=csv,noheader"], text=True).splitlines():
    idx, uuid = [x.strip() for x in line.split(",")]
    gpus[int(idx)] = uuid

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

arms = {
    "qwen4_35b_a3b": {"dir": "qwen4_35b_a3b-b", "gpu": 5, "port": 18081},
    "gemma4_31b": {"dir": "gemma4_31b-b", "gpu": 6, "port": 18082},
}
out = {}
for arm, info in arms.items():
    d = R / "servers" / info["dir"]
    smoke = json.loads((d / "synthetic-smoke.json").read_bytes())
    command = (d / "server-command.txt").read_text()
    started = next((ln.split("=", 1)[1] for ln in command.splitlines() if ln.startswith("utc_start=")), None)
    record = {
        "schema": "qwen4-cifar10-server/1",
        "arm": arm,
        "model": spec["arms"][arm],
        "settings": spec["settings"],
        "gpu_model": spec["gpu_model"],
        "gpu_uuid": gpus[info["gpu"]],
        "worker_gpu_uuid": worker_uuid,
        "binary_sha256": sha(Path("/data1/zli538/paperb_qwen4_20261206/exp3/llama-ada-527b671-b/build-ada/bin/llama-server")),
        "worker_environment_sha256": pre["worker_environment_sha256"],
        "preflight_sha256": sha(pre_path),
        "base_url": "http://127.0.0.1:%d/v1" % info["port"],
        "synthetic_smoke_pass": bool(smoke["pass"]),
        "synthetic_smoke_sha256": sha(d / "synthetic-smoke.json"),
        "server_command_sha256": sha(d / "server-command.txt"),
        "server_log_sha256": sha(d / "server.log"),
        "hostname": "ucrtasl",
        "server_start_utc": started,
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    path = d / "server-receipt.json"
    path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    out[arm] = {"path": str(path), "sha256": sha(path)}
print(json.dumps(out, indent=2, sort_keys=True))
