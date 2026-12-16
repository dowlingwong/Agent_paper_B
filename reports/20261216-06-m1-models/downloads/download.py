import json, os, time
from pathlib import Path
os.environ["HF_HUB_DISABLE_XET"] = "1"
from huggingface_hub import snapshot_download
ROOT = Path("/ceph/dwong/m1-models-20261216")
MODELS = [
    ("d3-ultra", "vllm-sr/d3-ultra", "3ac9ff15579ca9193a0d44f4fa9056f2ea62731d"),
    ("glide-27b", "fastino/GLiDE-27B", "061c7d4312670f98261c007f5fd24851a64124dc"),
    ("nemotron-3.5-lightning", "nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16", "a9904d24bcc1d289a1950fa9d2b978c47cf903b9"),
]
for name, repo, rev in MODELS:
    dest = ROOT / name
    marker = ROOT / f"{name}.status"
    if marker.is_file() and marker.read_text().startswith("DONE"):
        print(f"SKIP {name} already DONE", flush=True)
        continue
    t0 = time.perf_counter()
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    print(f"START {name} {repo}@{rev} {ts}", flush=True)
    try:
        snapshot_download(repo_id=repo, revision=rev, local_dir=str(dest), max_workers=4)
        marker.write_text(f"DONE {name} {repo}@{rev} {time.perf_counter()-t0:.1f}s\n")
        print(f"DONE {name} {time.perf_counter()-t0:.1f}s", flush=True)
    except Exception as exc:
        marker.write_text(f"FAILED {name} {type(exc).__name__}: {exc}\n")
        print(f"FAILED {name} {type(exc).__name__}: {exc}", flush=True)
        raise
