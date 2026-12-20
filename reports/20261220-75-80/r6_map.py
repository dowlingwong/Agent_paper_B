"""Proposed R6 map (harness_data_cache_sha256) from the published 27 Nov rebuild manifest = the §4A audit root."""
import hashlib
import json
import subprocess

REPO = "/Users/wongdowling/Documents/agent_paper_B-workers/compute"
SPEC = "origin/main:docs/r1/reports/screen_cache_rebuild_20261127/captures/cache_MANIFEST.json"
PRIMARY = ("openml_breast_w", "openml_climate", "openml_credit_approval", "openml_ionosphere", "openml_sonar")
raw = subprocess.run(["git", "-C", REPO, "show", SPEC], capture_output=True, check=True).stdout
commit = subprocess.run(["git", "-C", REPO, "log", "-1", "--format=%H", "origin/main", "--",
                         "docs/r1/reports/screen_cache_rebuild_20261127/captures/cache_MANIFEST.json"],
                        capture_output=True, text=True, check=True).stdout.strip()
man = json.loads(raw)
mapping, content = {}, {}
for node in PRIMARY:
    for rel, rec in sorted(man["nodes"][node]["files"].items()):
        key = f"nodes/{node}/data_cache/{rel}"
        mapping[key] = rec["sha256"]
        content[key] = rec["content_sha256"]
doc = {"schema": "b4f_r6_cache_map_proposal/v1",
       "source": {"path": SPEC.split(":", 1)[1], "last_commit_on_main": commit,
                  "file_sha256": hashlib.sha256(raw).hexdigest(), "created_utc": man["created_utc"],
                  "host": man["host"], "harness_commit": man["harness_commit"]},
       "a4_audit_root": "/var/tmp/pbc-20261218-59-a4c/data_cache_20261127T134927Z",
       "harness_data_cache_sha256": mapping, "content_sha256": content,
       "files": len(mapping)}
doc["map_sha256"] = hashlib.sha256(json.dumps(mapping, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
print(json.dumps(doc, indent=1, sort_keys=True))
