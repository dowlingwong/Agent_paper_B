#!/usr/bin/env python3
"""Derive the Paper C (b) per-root development readout from the sealed archives.

Read-only with respect to the seal path.  For each of the twelve signed roots it:

  * verifies the source archive SHA-256 against the reviewed SEALROOT manifest;
  * extracts the exact ``<node>__s<seed>/result.json`` member;
  * reads the ``<config>.jsonl`` fresh-audit journals named by the union of the
    start configuration and the retained (kept) configurations;
  * counts expected / valid / invalid fresh audit rows and checks the ten audit
    seeds.

The campaign-seed baseline (``start.jsonl``) is deliberately excluded from the
coverage count, as the signed readout requires.

Usage:
  derive_readout.py --seal-dir DIR --manifest FILE --out DIR
"""

import argparse
import hashlib
import io
import json
import os
import shutil
import sys
import tarfile

ROOTS = [
    ("digits_mlp", 62000, "digits_mlp__s62000.reattempt-20261201T0423Z.tar"),
    ("digits_mlp", 62001, "digits_mlp__s62001.tar"),
    ("digits_mlp", 62002, "digits_mlp__s62002.tar"),
    ("digits_mlp", 62003, "digits_mlp__s62003.tar"),
    ("digits_mlp", 62004, "digits_mlp__s62004.tar"),
    ("digits_mlp", 62005, "digits_mlp__s62005.tar"),
    ("tabular_mlp", 62006, "tabular_mlp__s62006.tar"),
    ("tabular_mlp", 62007, "tabular_mlp__s62007.tar"),
    ("tabular_mlp", 62008, "tabular_mlp__s62008.tar"),
    ("tabular_mlp", 62009, "tabular_mlp__s62009.tar"),
    ("tabular_mlp", 62010, "tabular_mlp__s62010.tar"),
    ("tabular_mlp", 62011, "tabular_mlp__s62011.tar"),
]

EXCLUDED = {
    "digits_mlp__s62000.tar",  # failed lost-forward attempt; preserved, not used
    "digits_mlp__s62000.STOP.json",  # STOP scene of that attempt
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(path):
    """Return {basename: sha256} from a 'sha  /abs/path' manifest."""
    out = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            digest, _, p = line.partition("  ")
            out[os.path.basename(p.strip())] = digest.strip()
    return out


def read_tar_members(tar_path):
    """Return {member_basename: bytes} for result.json and root-level .jsonl files."""
    result = {}
    with tarfile.open(tar_path, "r:") as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            name = m.name
            parts = name.split("/")
            if len(parts) != 2:
                continue
            base = parts[1]
            if base == "result.json" or base.endswith(".jsonl"):
                result[base] = tf.extractfile(m).read()
    return result


def audit_rows(blob):
    rows = []
    for line in blob.splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seal-dir", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    manifest = load_manifest(args.manifest)
    os.makedirs(args.out, exist_ok=True)
    roots_dir = os.path.join(args.out, "roots")
    os.makedirs(roots_dir, exist_ok=True)

    records = []
    errors = []
    for node, seed, archive in ROOTS:
        root_name = f"{node}__s{seed}"
        archive_path = os.path.join(args.seal_dir, archive)
        rec = {
            "node": node,
            "seed": seed,
            "root": root_name,
            "source_archive": archive,
        }

        if not os.path.isfile(archive_path):
            errors.append(f"{root_name}: missing archive {archive}")
            rec["error"] = "missing_archive"
            records.append(rec)
            continue

        expected_sha = manifest.get(archive)
        if expected_sha is None:
            errors.append(f"{root_name}: archive not in manifest")
            rec["error"] = "not_in_manifest"
            records.append(rec)
            continue
        observed_sha = sha256_file(archive_path)
        rec["source_archive_sha256"] = observed_sha
        rec["source_archive_sha256_matches_manifest"] = observed_sha == expected_sha
        if observed_sha != expected_sha:
            errors.append(f"{root_name}: archive sha mismatch")
            rec["error"] = "archive_sha_mismatch"
            records.append(rec)
            continue

        members = read_tar_members(archive_path)
        if "result.json" not in members:
            errors.append(f"{root_name}: no result.json in archive")
            rec["error"] = "missing_result_json"
            records.append(rec)
            continue

        result_bytes = members["result.json"]
        target_dir = os.path.join(roots_dir, root_name)
        os.makedirs(target_dir, exist_ok=True)
        with open(os.path.join(target_dir, "result.json"), "wb") as f:
            f.write(result_bytes)

        result = json.loads(result_bytes)
        rec["result_json_sha256"] = hashlib.sha256(result_bytes).hexdigest()
        rec["result_json_bytes"] = len(result_bytes)
        rec["result_node"] = result.get("node")
        rec["result_seed"] = result.get("seed")
        rec["start_config"] = result.get("start_config")
        rec["kept_configs"] = [k.get("config") for k in result.get("kept", [])]
        rec["terminal_config"] = (result.get("terminal") or {}).get("config")
        rec["audit_seeds"] = result.get("audit_seeds", [])
        rec["sigma_d"] = result.get("sigma_d")
        rec["trial_one"] = result.get("trial_one")

        if rec["result_node"] != node or rec["result_seed"] != seed:
            errors.append(f"{root_name}: result node/seed mismatch")
            rec["error"] = "result_identity_mismatch"
            records.append(rec)
            continue

        # Union of the start configuration and every retained configuration.
        distinct = []
        for cfg in [rec["start_config"]] + rec["kept_configs"]:
            if cfg and cfg not in distinct:
                distinct.append(cfg)
        rec["distinct_configs"] = distinct
        rec["expected_rows"] = 10 * len(distinct)
        rec["audit_seeds_count"] = len(rec["audit_seeds"])
        rec["audit_seeds_unique"] = len(set(rec["audit_seeds"])) == len(rec["audit_seeds"])

        per_config = []
        total_rows = total_valid = total_invalid = 0
        for cfg in distinct:
            blob = members.get(f"{cfg}.jsonl")
            entry = {"config": cfg}
            roles = []
            if cfg == rec["start_config"]:
                roles.append("start")
            if cfg in rec["kept_configs"]:
                roles.append("kept")
            if cfg == rec["terminal_config"]:
                roles.append("terminal")
            entry["roles"] = roles
            if blob is None:
                entry.update({"journal_present": False, "rows": 0, "valid": 0,
                              "invalid": 0, "seed_set_ok": False})
                total_invalid += 10
                per_config.append(entry)
                errors.append(f"{root_name}: missing journal {cfg}.jsonl")
                continue
            rows = audit_rows(blob)
            seeds = [r.get("seed") for r in rows]
            valid = sum(1 for r in rows if r.get("success") is True and r.get("failure") is None)
            invalid = len(rows) - valid
            seed_set_ok = (
                len(rows) == 10
                and len(set(seeds)) == 10
                and set(seeds) == set(rec["audit_seeds"])
            )
            entry.update({
                "journal_present": True,
                "journal_sha256": hashlib.sha256(blob).hexdigest(),
                "rows": len(rows),
                "valid": valid,
                "invalid": invalid,
                "duplicate_seeds": len(seeds) - len(set(seeds)),
                "seed_set_ok": seed_set_ok,
            })
            if not seed_set_ok:
                errors.append(f"{root_name}: seed set not exact for {cfg}.jsonl")
            total_rows += len(rows)
            total_valid += valid
            total_invalid += invalid
            per_config.append(entry)

        rec["per_config"] = per_config
        rec["rows_present"] = total_rows
        rec["valid_rows"] = total_valid
        rec["invalid_rows"] = total_invalid
        rec["missing_rows"] = max(0, rec["expected_rows"] - total_rows)
        rec["coverage_ok"] = (
            total_rows == rec["expected_rows"]
            and total_valid == rec["expected_rows"]
            and total_invalid == 0
            and all(e.get("seed_set_ok") for e in per_config)
        )
        records.append(rec)

    coverage = {
        "attempt_id": "20261130T1235Z-a02",
        "spec_sha256": "355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f",
        "manifest": os.path.basename(args.manifest),
        "manifest_sha256": sha256_file(args.manifest),
        "roots": records,
        "totals": {
            "roots": len(records),
            "expected_rows": sum(r.get("expected_rows", 0) for r in records),
            "rows_present": sum(r.get("rows_present", 0) for r in records),
            "valid_rows": sum(r.get("valid_rows", 0) for r in records),
            "invalid_rows": sum(r.get("invalid_rows", 0) for r in records),
            "missing_rows": sum(r.get("missing_rows", 0) for r in records),
            "coverage_ok_roots": sum(1 for r in records if r.get("coverage_ok")),
        },
        "errors": errors,
    }

    with open(os.path.join(args.out, "COVERAGE.json"), "w", encoding="utf-8") as f:
        json.dump(coverage, f, indent=2, sort_keys=True)
        f.write("\n")

    # Metadata-only TSV for quick reading.
    header = ["root", "node", "seed", "source_archive", "source_archive_sha256",
              "result_json_sha256", "start_config", "distinct_configs",
              "expected_rows", "rows_present", "valid_rows", "invalid_rows",
              "missing_rows", "coverage_ok"]
    with open(os.path.join(args.out, "COVERAGE.tsv"), "w", encoding="utf-8") as f:
        f.write("\t".join(header) + "\n")
        for r in records:
            f.write("\t".join(str(r.get(k, "")) for k in header) + "\n")

    print(json.dumps(coverage["totals"], indent=2, sort_keys=True))
    if errors:
        print("ERRORS:", file=sys.stderr)
        for e in errors:
            print("  " + e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
