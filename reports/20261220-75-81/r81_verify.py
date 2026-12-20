"""compute -75 add. 81 R6.3: verify fetched OpenML caches against the published cache_MANIFEST.json.

Read-only. For each of the five primary nodes:
* the set of files under ``<nodes>/<node>/data_cache`` equals the manifest's file set exactly
  (no links, no special files, nothing extra, nothing missing);
* every file's decompressed-content SHA-256 equals the manifest ``content_sha256``;
* every ARFF file's own SHA-256 equals the manifest ``sha256`` byte for byte.
Writes the verdict, the gzip header mtimes, and the R6 map (new per-file SHA-256 keyed
``nodes/<node>/data_cache/<rel>``). Exit 0 = PASS, 3 = mismatch (STOP).

usage: python -I -B r81_verify.py <nodes_dir> <cache_MANIFEST.json> <out_json>
"""
import gzip
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
TASKS = ["openml_breast_w", "openml_climate", "openml_credit_approval", "openml_ionosphere", "openml_sonar"]


def main(nodes_dir: str, manifest_path: str, out_path: str) -> int:
    nodes = Path(nodes_dir).resolve()
    mbytes = Path(manifest_path).read_bytes()
    manifest = json.loads(mbytes)
    out = {"manifest_sha256": hashlib.sha256(mbytes).hexdigest(),
           "manifest_created_utc": manifest.get("created_utc"),
           "manifest_harness_commit": manifest.get("harness_commit"),
           "manifest_host": manifest.get("host"),
           "files": {}, "mismatches": [], "r6_map": {}}
    for task in TASKS:
        want = manifest["nodes"][task]["files"]
        cache = nodes / task / "data_cache"
        got = {}
        if cache.is_symlink() or not cache.is_dir():
            out["mismatches"].append({"node": task, "file": None, "reason": "data_cache missing or not a directory"})
            continue
        for item in sorted(cache.rglob("*")):
            rel = item.relative_to(cache).as_posix()
            if item.is_symlink():
                out["mismatches"].append({"node": task, "file": rel, "reason": "link"})
            elif item.is_dir():
                continue
            elif not item.is_file():
                out["mismatches"].append({"node": task, "file": rel, "reason": "special file"})
            else:
                got[rel] = item.read_bytes()
        for rel in sorted(set(got) - set(want)):
            out["mismatches"].append({"node": task, "file": rel, "reason": "not in manifest"})
        for rel in sorted(set(want) - set(got)):
            out["mismatches"].append({"node": task, "file": rel, "reason": "missing"})
        for rel in sorted(set(got) & set(want)):
            raw = got[rel]
            rec = want[rel]
            file_sha = hashlib.sha256(raw).hexdigest()
            try:
                content_sha = hashlib.sha256(gzip.decompress(raw)).hexdigest()
            except Exception as exc:  # noqa: BLE001
                content_sha = f"undecodable:{type(exc).__name__}"
            row = {"bytes": len(raw), "sha256": file_sha, "content_sha256": content_sha,
                   "content_equal": content_sha == rec["content_sha256"],
                   "file_equal": file_sha == rec["sha256"], "arff": bool(rec["arff"]),
                   "gzip_mtime": int.from_bytes(raw[4:8], "little") if raw[:2] == b"\x1f\x8b" else None,
                   "manifest_sha256": rec["sha256"], "manifest_content_sha256": rec["content_sha256"]}
            key = f"nodes/{task}/data_cache/{rel}"
            out["files"][key] = row
            if not row["content_equal"]:
                out["mismatches"].append({"node": task, "file": rel, "reason": "content_sha256 differs"})
            if row["arff"] and not row["file_equal"]:
                out["mismatches"].append({"node": task, "file": rel, "reason": "ARFF file sha256 differs"})
            out["r6_map"][key] = file_sha
    out["pass"] = not out["mismatches"] and len(out["r6_map"]) == sum(
        len(manifest["nodes"][t]["files"]) for t in TASKS)
    out["r6_map_sha256"] = hashlib.sha256(
        json.dumps(out["r6_map"], sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    Path(out_path).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"pass": out["pass"], "files": len(out["r6_map"]), "mismatches": out["mismatches"],
                      "r6_map_sha256": out["r6_map_sha256"]}))
    return 0 if out["pass"] else 3


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2], sys.argv[3]))
