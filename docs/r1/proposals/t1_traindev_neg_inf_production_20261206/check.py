"""Metadata checks for the reviewed T1 train/dev driver."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()
sys.path[:0] = [str(ROOT), str(ROOT / "sweep2/t1_tasl")]

import g5_assemble as assembly
import g5_seal as seal
import g5_tasl as g5
from r1.c3 import p3_split, release
from r1.c3.analysis_guard import require_d8_confirmation

SPEC = Path(assembly.SPEC_REL)
NOTE = Path(g5.NOTE_DIR) / "c3_t1_labels_20261128.md"
TITANIC = SPEC.with_name("g5_tasl_addendum_mlgym_titanic_20261128.json")
MAIN_NODES = set(p3_split.T1_NODES_V1) - {g5.AR}
NODES = MAIN_NODES | {"mlgym_titanic"}
READER_ROW = "R1-G5-T1-TRAINDEV-SEALED-READER"
READER_SHA = "bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e"
RELEASE_SHA = "554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18"
AMENDMENT_SHA = "6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8"


def require(condition, message):
    if not condition:
        raise SystemExit(f"STOP: {message}")


def fingerprint(path):
    digest = hashlib.sha256()
    size = lines = 0
    with path.open("rb") as stream:
        while block := stream.read(1024 * 1024):
            digest.update(block)
            size += len(block)
            lines += block.count(b"\n")
    return {"sha256": digest.hexdigest(), "bytes": size, "lines": lines}


def preflight(local_harness):
    require_d8_confirmation()
    plan = Path("docs/r1/PLAN.md").read_text(encoding="utf-8")
    reader_rows = [text for key, text in release.author_rows(plan) if key == READER_ROW]
    require(len(reader_rows) == 1 and hashlib.sha256(reader_rows[0].encode()).hexdigest() == READER_SHA,
            "exact sealed-reader authority required")
    row = release.release_row("T1", "traindev", writing=True)
    require(row["decision_sha256"] == RELEASE_SHA and row["split_sha256"] == p3_split.P3_SPLIT_V2_SHA256
            and not release.test_released("T1"), "exact eight-node train/dev authority required before T1 test release")
    require("g5_tail_amendment_sha256" in row, "signed tail-law amendment required")
    require(set(row["g1b_summaries"]) == NODES, "closed eight-node roster required")
    main = g5.load_spec(SPEC)
    g5.check_seven_copy(main, g5.G._read_main)
    readings = assembly.bind_readings(main, SPEC, NOTE)
    require(readings["campaign_divergent_delta_hat"] == "neg_inf"
            and readings["amendment"]["sha256"] == AMENDMENT_SHA, "exact signed readings amendment required")
    addenda, _ = assembly._addendum_specs(main, fingerprint(SPEC)["sha256"], row, [TITANIC])
    titanic = addenda["mlgym_titanic"]
    for spec, nodes in ((main, MAIN_NODES), (titanic, {"mlgym_titanic"})):
        assembly.noise_by_node(spec, {**row, "g1b_summaries": {node: row["g1b_summaries"][node] for node in nodes}})

    def node_git(args):
        # The inert mode resolves the original Git blob at the original commit in a local object store.
        # The production mode uses the signed TASL-2 checkout path.
        if local_harness:
            return g5.G._sh([*args[:2], local_harness, *args[3:]])
        return g5.G._sh(args)

    metrics = assembly.node_spec_preflight(main, MAIN_NODES, git=node_git)
    metrics.update(assembly.node_spec_preflight(titanic, {"mlgym_titanic"}, git=node_git))
    require(set(metrics) == NODES, "canonical node-spec coverage is incomplete")
    g5.check_import_sources(ROOT)
    print(f"{READER_SHA}  {READER_ROW}")
    print(json.dumps(row, sort_keys=True))
    for node, metric in sorted(metrics.items()):
        print("node-spec preflight PASS", node, metric["metric_direction"], metric["suite"])


def readers():
    snapshots = {}
    for spec_path in (SPEC, TITANIC):
        spec = g5.load_spec(spec_path)
        root = seal.sealed_run(spec)
        require(root.is_dir(), f"bound seal directory is unavailable for {spec['run_id']}")
        log = root / seal.ACCESS_LOG
        try:
            snapshots[spec["run_id"]] = {"exists": True, **fingerprint(log)}
        except FileNotFoundError:
            snapshots[spec["run_id"]] = {"exists": False, "bytes": 0, "lines": 0}
    print(json.dumps(snapshots, indent=2, sort_keys=True))


def receipt(work):
    out = work / "release/g5/traindev"
    path = out / "RECEIPT.json"
    rec = json.loads(path.read_bytes())
    row = release.release_row("T1", "traindev", writing=True)
    require(all(rec.get(key) == value for key, value in row.items()), "receipt differs from the release authority")
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    require(rec["head"] == rec["published"] == head
            and (rec["source"], rec["tier"], rec["stage"]) == ("g5", "T1", "traindev"),
            "unexpected receipt checkout, source or stage")
    counts = rec["counts"]
    split_counts = counts["label_rows"]
    require(counts["released_label_rows"] == split_counts["train"] + split_counts["dev"]
            and counts["evaluation_rows"] == 0, "unexpected released label or evaluation counts")
    labels_name = "label_block.traindev.jsonl"
    labels = fingerprint(out / labels_name)
    require(rec["outputs"] == {labels_name: labels["sha256"]} and labels["lines"] == counts["released_label_rows"]
            and {entry.name for entry in out.iterdir()} == {"RECEIPT.json", labels_name},
            "unexpected release outputs or train/dev label hash")
    integrity = rec["integrity"]
    build_path = work / "table/build.json"
    completion_path = work / "evidence/evidence_completion.json"
    build_sha = fingerprint(build_path)["sha256"]
    completion_sha = fingerprint(completion_path)["sha256"]
    require(integrity["pass"] is True and integrity["stage"] == "traindev"
            and integrity["completion_sha256"] == completion_sha
            and integrity["completion"]["build_sha256"] == build_sha, "receipt lacks verified G.5 integrity")
    build = json.loads(build_path.read_bytes())
    require(set(build["nodes"]) == NODES and set(build["addenda"]) == {"mlgym_titanic"}
            and build["readings"]["campaign_divergent_delta_hat"] == "neg_inf"
            and build["readings"]["amendment"]["sha256"] == AMENDMENT_SHA
            and not (work / "table/extra_tasks").exists() and not (work / "evidence/extra_tasks").exists(),
            "unexpected build roster, readings or sibling output")
    print(json.dumps({
        **{key: rec[key] for key in ("schema", "source", "tier", "stage", "head", "published",
                                    "inputs", "outputs", "release_checks_sha256", "utc")},
        **row,
        "receipt_sha256": fingerprint(path)["sha256"],
        "build_sha256": build_sha,
        "integrity": {"check": integrity["check"], "pass": True, "completion_sha256": completion_sha},
        "counts": {"label_rows": split_counts, "released_label_rows": counts["released_label_rows"],
                   "evaluation_rows": counts["evaluation_rows"]},
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["preflight", local_harness]:
            preflight(local_harness)
        case ["readers"]:
            readers()
        case ["receipt", work]:
            receipt(Path(work))
        case _:
            raise SystemExit("use preflight LOCAL_HARNESS, readers or receipt WORK")
