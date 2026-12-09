"""Build the signed D.3b audit admission from sealed accounting metadata."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

RUN_ID = "d3b-prod-20261208-a"
PAPER_COMMIT = "ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3"
NOTE_SHA = "3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4"
MANIFEST_SHA = "e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f"
ALLOWLIST_SHA = "a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c"
NODES = ("digits_mlp", "openml_breast_w", "openml_climate", "openml_credit_approval",
         "openml_ionosphere", "openml_sonar", "tabular_mlp")
ATTEMPTS = ("run-20261208a-attempt-03", "run-20261208a-attempt-04", "run-20261208a-attempt-05")
TAGS = tuple(f"{i:02d}" for i in range(1, 15))
SHA = re.compile(r"[0-9a-f]{64}")
ADMITTED_RUNTIME = {
    ("yaml.parser.ParserError", "truncated_mapping_value"),
    ("TypeError", "max_depth_null_benchmark.py:164"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(root, name):
    path = root / name
    require(path.resolve() == path and path.is_file(), f"{path}: missing or aliased metadata")
    return path.read_bytes()


def read_pinned(root, name, pin):
    raw = read(root, name)
    require(digest(raw) == pin, f"{root / name}: metadata SHA-256 differs")
    return raw


def seal_entries(seal):
    """Index original seal members, recognizing the host wrapper's leading './'."""
    entries = {}
    for line in seal.decode("utf-8").splitlines():
        sha, separator, name = line.partition("  ")
        name = name.removeprefix("./")
        path = PurePosixPath(name)
        require(separator and SHA.fullmatch(sha) and name and not path.is_absolute()
                and ".." not in path.parts and path.as_posix() == name and name not in entries,
                f"invalid or repeated seal member: {name!r}")
        entries[name] = sha
    return entries


def count(value):
    return type(value) is int and value >= 0


def charged_runs(directory, seal, arm, node):
    entries = seal_entries(seal)
    chunk = json.loads(read_pinned(directory, "chunk.json", entries["chunk.json"]))
    summary = json.loads(read_pinned(directory, "summary.json", entries["summary.json"]))
    instances = [f"{node}__s{seed}" for seed in range(6201, 6219)]
    identity = {"stage": "b", "arm": arm, "node": node, "repetition": 0}
    require(all(chunk.get(k) == summary.get(k) == v for k, v in identity.items())
            and chunk["schema"] == "r1_d3_chunk/v1" and chunk["status"] == "complete"
            and chunk["W"] == 20 and chunk["llm_cap"] == 80 and chunk["instances"] == instances
            and summary["schema"] == "r1_d3_chunk_summary/v1" and summary["campaigns"] == 18,
            f"{directory}: wrong or incomplete chunk")
    campaigns = summary["campaigns_detail"]
    require([row["instance_id"] for row in campaigns] == instances
            and all(all(row.get(k) == v for k, v in identity.items())
                    and row["ended_on"] in {"worker_runs", "llm_call_cap", "no_fundable_candidate"}
                    and count(row["worker_runs"]) and row["worker_runs"] <= 20
                    and count(row["llm_calls"]) and row["llm_calls"] <= 80 for row in campaigns),
            f"{directory}: invalid campaign accounting")
    total = sum(row["worker_runs"] for row in campaigns)
    require(total > 0 and summary["worker_runs"] == total, f"{directory}: invalid charged-run total")
    return total, set(instances)


def classify(tag, row, charged, instances):
    # The reviewer compares this accounting-only projection with the underlying sealed records.
    successes, invalid, other, preconditions = (
        row[k] for k in ("successes", "invalid_config", "other_worker_failures",
                         "proposal_precondition_failed"))
    runtime = row["runtime_errors"]
    require(all(map(count, (successes, invalid, other, preconditions))) and isinstance(runtime, list)
            and successes + invalid + other + len(runtime) == charged,
            f"chunk {tag}: classification does not reconcile with sealed charged runs")
    require(SHA.fullmatch(row["evidence_sha256"]), f"chunk {tag}: missing classification evidence hash")
    trial_ids = set()
    for incident in runtime:
        trial = incident["trial_id"]
        match = re.fullmatch(r"(.+)-trial-([0-9]{3})", trial)
        require(match and match[1] in instances and 1 <= int(match[2]) <= 80 and trial not in trial_ids,
                f"chunk {tag}: invalid or repeated runtime-error trial ID")
        trial_ids.add(trial)
        require((incident["exception_class"], incident["diagnosis"]) in ADMITTED_RUNTIME,
                f"chunk {tag}: non-admitted runtime_error {incident['exception_class']} at {trial}")
    return charged - successes, [
        {"tag": tag, **{k: incident[k] for k in ("trial_id", "exception_class", "diagnosis")},
         "counted_as": "invalid_config"}
        for incident in runtime
    ]


def build(production, allowlist_raw, completion_raw, completion_sha):
    production = production.resolve(strict=True)
    require(digest(allowlist_raw) == ALLOWLIST_SHA, "prior-attempt allowlist differs from the accepted a05 copy")
    allowlist = json.loads(allowlist_raw)["seals"]
    require(digest(completion_raw) == completion_sha, "completion receipt SHA-256 differs")
    completion = json.loads(completion_raw)
    bindings = {"schema": "r1_d3b_production_completion/v1", "run_id": RUN_ID,
                "paper_commit": PAPER_COMMIT, "journal_id": f"{RUN_ID}-a05",
                "driver_exit": 0, "other_section_10_checks": "PASS"}
    require(all(completion.get(k) == v for k, v in bindings.items())
            and type(completion["driver_exit"]) is int,
            "completion receipt must attest to the successful a05 exit and the other signed gates")
    current = production / ATTEMPTS[2]
    require(not (current / "STOP.json").exists() and read(current, "DONE") == b"DONE\n"
            and read(current, "RUN_ID") == f"{RUN_ID}\n".encode(), "a05 is not complete")
    roots = json.loads(read_pinned(current, "chunk_roots.json", completion["chunk_roots_sha256"]))
    classifications = completion["chunks"]
    require(set(roots) == set(classifications) == set(TAGS), "expected exactly tags 01–14")
    chunks, disclosures = {}, []
    roster = [(arm, node) for node in NODES for arm in ("A3", "A5")]
    for index, (tag, (arm, node)) in enumerate(zip(TAGS, roster, strict=True)):
        attempt = ATTEMPTS[0 if index < 7 else 1 if index == 7 else 2]
        path = production / attempt / "chunks" / f"{tag}-{arm}-{node}"
        root = roots[tag]
        seal_sha = root["seal_sha256"]
        require(root["arm"] == arm and root["node"] == node and root["state"] == "sealed"
                and root["run_root"] == str(path) and SHA.fullmatch(seal_sha)
                and (tag not in allowlist or seal_sha == allowlist[tag]),
                f"chunk {tag}: accepted attempt root or seal differs")
        classification = classifications[tag]
        require(classification["seal_sha256"] == seal_sha and type(classification["chunk_exit"]) is int
                and classification["chunk_exit"] == 0, f"chunk {tag}: mismatched seal or unsuccessful exit")
        seal = read_pinned(path, "SHA256SUMS", seal_sha)
        charged, instances = charged_runs(path, seal, arm, node)
        failures, incidents = classify(tag, classification, charged, instances)
        disclosures.extend(incidents)
        chunks[f"{arm}__{node}__r0"] = {
            "seal_sha256": seal_sha, "charged_runs": charged, "worker_failures": failures,
        }
    charged = sum(row["charged_runs"] for row in chunks.values())
    failed = sum(row["worker_failures"] for row in chunks.values())
    require(10000 * failed <= 1853 * charged, f"worker-failure STOP: {failed}/{charged} exceeds 18.53%")
    return {
        "schema": "r1_d3b_audit_admission/v1", "run_id": RUN_ID, "paper_commit": PAPER_COMMIT,
        "note_sha256": NOTE_SHA, "manifest_sha256": MANIFEST_SHA, "section_10_verdict": "PASS",
        "driver_exit": 0, "completion_receipt_sha256": completion_sha, "chunks": chunks,
    }, disclosures


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--production-root", type=Path, required=True)
    parser.add_argument("--expected-seals", type=Path, required=True)
    parser.add_argument("--completion", type=Path, required=True)
    parser.add_argument("--completion-sha256", required=True)
    parser.add_argument("--out", type=Path, required=True, help="new admission JSON outside the attempt trees")
    args = parser.parse_args(argv)
    try:
        require(not args.out.resolve().is_relative_to(args.production_root.resolve()),
                "write the admission outside the production tree")
        admission, disclosures = build(args.production_root, args.expected_seals.read_bytes(),
                                       args.completion.read_bytes(), args.completion_sha256)
        raw = (json.dumps(admission, indent=2, sort_keys=True) + "\n").encode()
        with args.out.open("xb") as output:
            output.write(raw)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print(f"Admission refused: {exc}", file=sys.stderr)
        return 2
    print(f"{digest(raw)}  {args.out}")
    for incident in disclosures:
        print(json.dumps(incident, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
