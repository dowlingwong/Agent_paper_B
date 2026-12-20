"""compute -75 add. 81 R6.3: fresh OpenML fetch with the pinned harness 9bb4168 fetch code.

Each node's ``benchmark.py`` and ``dataset.json`` are the 9bb4168 blobs (git archive), staged in a
private directory (never a harness checkout). ``_load_frame()`` is the harness's own call:
``fetch_openml(data_id=DATA_ID, as_frame=True, parser="auto", data_home=str(CACHE_DIR))`` with
``CACHE_DIR = <staging>/nodes/<node>/data_cache``. No bytecode is written.

usage: python -I -B r81_fetch.py <staging_nodes_dir> <out_json>
"""
import datetime
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
TASKS = ["openml_breast_w", "openml_climate", "openml_credit_approval", "openml_ionosphere", "openml_sonar"]


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def main(nodes_dir: str, out_path: str) -> int:
    nodes = Path(nodes_dir).resolve()
    import sklearn  # noqa: F401 - version recorded
    out = {"tasks": {}, "sklearn": sklearn.__version__, "python": sys.version, "started": utc()}
    for task in TASKS:
        node = nodes / task
        bench = node / "benchmark.py"
        rec = {"benchmark_sha256": hashlib.sha256(bench.read_bytes()).hexdigest(),
               "dataset_json_sha256": hashlib.sha256((node / "dataset.json").read_bytes()).hexdigest()}
        cache = node / "data_cache"
        if cache.exists() and any(cache.rglob("*")):
            raise SystemExit(f"{task}: staging cache {cache} is not empty before the fetch")
        spec = importlib.util.spec_from_file_location(f"r81_{task}_benchmark", bench)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if Path(mod.CACHE_DIR).resolve() != cache.resolve():
            raise SystemExit(f"{task}: CACHE_DIR {mod.CACHE_DIR} is not the staging cache {cache}")
        rec.update({"node_name": mod.NODE_NAME, "data_id": mod.DATA_ID, "dataset_name": mod.DATASET_NAME,
                    "target": mod.TARGET_NAME, "fetch_start": utc()})
        x, y = mod._load_frame()
        rec.update({"fetch_end": utc(), "rows": int(x.shape[0]), "columns": int(x.shape[1]),
                    "target_rows": int(y.shape[0])})
        out["tasks"][task] = rec
        print(json.dumps({task: rec}), flush=True)
    out["ended"] = utc()
    Path(out_path).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
