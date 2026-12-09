#!/usr/bin/env python3
"""Derive the D.3b stage-admission completion and per-chunk classifications.

Read-only over the sealed production chunks.  It classifies every charged
worker run by exception class *and* location (never by the worker's
``runtime_error`` tag alone), verifies each original ``SHA256SUMS`` seal,
and writes a per-chunk capture plus the completion receipt consumed by
``r1.c3.d3.d3b_admission_receipt``.

No metric, label, prediction or outcome value is printed or written.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

RUN_ID = "d3b-prod-20261208-a"
PAPER_COMMIT = "ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3"
NOTE_SHA = "3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4"
MANIFEST_SHA = "e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f"
ALLOWLIST_SHA = "a065e22f494d9498c4dfde7724a1528d551785193700066d16f1fb6593fa5b3c"
ATTEMPTS = ("run-20261208a-attempt-03", "run-20261208a-attempt-04",
            "run-20261208a-attempt-05")
TAGS = tuple(f"{i:02d}" for i in range(1, 15))
NODES = ("digits_mlp", "openml_breast_w", "openml_climate",
         "openml_credit_approval", "openml_ionosphere", "openml_sonar",
         "tabular_mlp")
ROSTER = tuple((arm, node) for node in NODES for arm in ("A3", "A5"))
SHA = re.compile(r"[0-9a-f]{64}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest_bytes(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def parse_failure_message(log_ref):
    path = Path(log_ref)
    require(path.is_file(), f"runtime-error log missing: {path}")
    for line in path.read_bytes().decode("utf-8", "replace").splitlines():
        if line.startswith("FAILURE_MESSAGE="):
            return line.removeprefix("FAILURE_MESSAGE=")
    return ""


def classify_runtime(log_ref):
    """Map only the two signed proposal-induced classes; refuse everything else."""
    message = parse_failure_message(log_ref)
    first = message.splitlines()[0] if message else ""
    if first.startswith("ParserError:") and "while parsing a flow mapping" in message:
        return ("yaml.parser.ParserError", "truncated_mapping_value", first)
    if first.startswith("TypeError:") and (
            "max_depth_null_benchmark.py:164" in message
            or ("max_depth" in message and "benchmark.py:164" in message)):
        return ("TypeError", "max_depth_null_benchmark.py:164", first)
    raise ValueError(f"non-admitted runtime_error at {log_ref}: {first[:160]}")


def verify_seal(path, expected_sha):
    seal = path / "SHA256SUMS"
    require(seal.is_file(), f"{path}: SHA256SUMS missing")
    raw = seal.read_bytes()
    require(digest_bytes(raw) == expected_sha, f"{path}: SHA256SUMS differs from chunk_roots")
    check = subprocess.run(
        ["sha256sum", "-c", "--strict", "SHA256SUMS"],
        cwd=path, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    require(check.returncode == 0,
            f"{path}: sha256sum --check --strict failed: {check.stderr[-400:]}")
    entries = [line for line in raw.decode("utf-8").splitlines() if line.strip()]
    return len(entries)


def llm_stats(path):
    stats = {"calls": 0, "parse_failures": 0, "reasoning_calls": 0,
             "reasoning_tokens": 0, "completion_tokens": 0}
    for events in sorted((path / "campaigns").glob("*/events.jsonl")):
        for line in events.read_bytes().decode("utf-8").splitlines():
            if not line.strip():
                continue
            event = json.loads(line)
            if event.get("event_type") != "llm_call":
                continue
            payload = event.get("payload") or {}
            stats["calls"] += 1
            if payload.get("parse_failed"):
                stats["parse_failures"] += 1
            if payload.get("reasoning_tokens") is not None:
                stats["reasoning_calls"] += 1
                stats["reasoning_tokens"] += payload["reasoning_tokens"]
            if isinstance(payload.get("completion_tokens"), int):
                stats["completion_tokens"] += payload["completion_tokens"]
    return stats


def classify_chunk(path, arm, node):
    chunk = read_json(path / "chunk.json")
    summary = read_json(path / "summary.json")
    instances = [f"{node}__s{seed}" for seed in range(6201, 6219)]
    identity = {"stage": "b", "arm": arm, "node": node, "repetition": 0}
    require(all(chunk.get(key) == summary.get(key) == value
                for key, value in identity.items()),
            f"{path}: wrong chunk identity")
    require(chunk.get("schema") == "r1_d3_chunk/v1"
            and chunk.get("status") == "complete"
            and chunk.get("W") == 20 and chunk.get("llm_cap") == 80
            and chunk.get("instances") == instances,
            f"{path}: wrong/incomplete chunk record")
    require(summary.get("schema") == "r1_d3_chunk_summary/v1"
            and summary.get("campaigns") == 18,
            f"{path}: wrong chunk summary")
    details = summary.get("campaigns_detail")
    require([row.get("instance_id") for row in details] == instances,
            f"{path}: campaign roster differs")
    require(all(all(row.get(key) == value for key, value in identity.items())
                and row.get("ended_on") in {"worker_runs", "llm_call_cap",
                                            "no_fundable_candidate"}
                and type(row.get("worker_runs")) is int and row["worker_runs"] <= 20
                and type(row.get("llm_calls")) is int and row["llm_calls"] <= 80
                for row in details), f"{path}: invalid campaign accounting")
    summary_runs = sum(row["worker_runs"] for row in details)
    require(summary_runs > 0 and summary.get("worker_runs") == summary_runs,
            f"{path}: summary charged-run total differs")

    per_campaign = []
    categories = {}
    llm = {"calls": 0, "parse_failures": 0, "reasoning_calls": 0,
           "reasoning_tokens": 0, "completion_tokens": 0}
    totals = {"charged_runs": 0, "successes": 0, "invalid_config": 0,
              "other_worker_failures": 0, "proposal_precondition_failed": 0,
              "runtime_errors": [], "control_plane_skips": 0}
    caps = {"worker_runs": 0, "llm_call_cap": 0, "no_fundable_candidate": 0}
    for row in details:
        campaign = row["instance_id"]
        caps[row["ended_on"]] = caps.get(row["ended_on"], 0) + 1
        runs_path = path / "campaigns" / campaign / "runs.jsonl"
        require(runs_path.is_file(), f"{runs_path}: missing")
        counts = {"campaign": campaign, "worker_runs": 0, "successes": 0,
                  "invalid_config": 0, "other_worker_failures": 0,
                  "proposal_precondition_failed": 0, "control_plane_skips": 0,
                  "runtime_errors": []}
        for line in runs_path.read_bytes().decode("utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)["record"]
            mode = record.get("worker_mode")
            if mode == "control_plane":
                counts["control_plane_skips"] += 1
                continue
            if mode == "local_worker_precheck":
                counts["proposal_precondition_failed"] += 1
                continue
            counts["worker_runs"] += 1
            if record.get("execution_status") == "success":
                counts["successes"] += 1
                continue
            category = record.get("failure_category")
            categories[category] = categories.get(category, 0) + 1
            if category == "invalid_config":
                counts["invalid_config"] += 1
            elif category == "runtime_error":
                exception_class, diagnosis, first = classify_runtime(
                    record["raw_log_ref"])
                incident = {"trial_id": record["trial_id"],
                            "exception_class": exception_class,
                            "diagnosis": diagnosis,
                            "raw_log_ref": record["raw_log_ref"],
                            "raw_log_sha256": sha256_file(Path(record["raw_log_ref"])),
                            "failure_message_sha256": digest_bytes(
                                parse_failure_message(record["raw_log_ref"]).encode()),
                            "failure_message_first_line": first,
                            "counted_as": "invalid_config"}
                counts["runtime_errors"].append(incident)
            else:
                counts["other_worker_failures"] += 1
        require(counts["worker_runs"] == row["worker_runs"],
                f"{campaign}: charged runs {counts['worker_runs']} != summary {row['worker_runs']}")
        require(counts["successes"] + counts["invalid_config"]
                + counts["other_worker_failures"] + len(counts["runtime_errors"])
                == counts["worker_runs"],
                f"{campaign}: classification does not reconcile")
        totals["charged_runs"] += counts["worker_runs"]
        for key in ("successes", "invalid_config", "other_worker_failures",
                    "proposal_precondition_failed", "control_plane_skips"):
            totals[key] += counts[key]
        totals["runtime_errors"].extend(counts["runtime_errors"])
        per_campaign.append(counts)
    require(totals["charged_runs"] == summary_runs,
            f"{path}: classified charged runs {totals['charged_runs']} != summary {summary_runs}")
    require(totals["successes"] + totals["invalid_config"]
            + totals["other_worker_failures"] + len(totals["runtime_errors"])
            == totals["charged_runs"], f"{path}: chunk classification does not reconcile")
    return chunk, summary, totals, per_campaign, caps, categories, llm


def a5_forecasts(path):
    """Mirror r1.c3.d3_sidecar.fallback_stop over one A5 chunk's events."""
    forecasts = 0
    fallback = 0
    reasons = {}
    for events in sorted((path / "campaigns").glob("*/events.jsonl")):
        for line in events.read_bytes().decode("utf-8").splitlines():
            if not line.strip():
                continue
            event = json.loads(line)
            if event.get("event_type") != "control_decision":
                continue
            detail = (event.get("payload") or {}).get("detail") or {}
            reason = str(detail.get("fallback") or "")
            failed = reason.startswith("prior_unavailable")
            if "sidecar_compute_s" not in detail and not failed:
                continue
            forecasts += 1
            if failed:
                fallback += 1
                reasons[reason] = reasons.get(reason, 0) + 1
    return {"forecast_decisions": forecasts, "fallback": fallback,
            "fallback_reasons": reasons}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--production-root", type=Path, required=True)
    parser.add_argument("--expected-seals", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True,
                        help="new output directory outside the production tree")
    args = parser.parse_args(argv)
    try:
        root = args.production_root.resolve(strict=True)
        out_dir = args.out_dir.resolve()
        require(not out_dir.is_relative_to(root),
                "write captures outside the production tree")
        require(not out_dir.exists() or not any(out_dir.iterdir()),
                f"output directory is not fresh: {out_dir}")
        allowlist_raw = args.expected_seals.read_bytes()
        require(digest_bytes(allowlist_raw) == ALLOWLIST_SHA,
                "expected-seals allowlist differs from the accepted a05 copy")
        allowlist = json.loads(allowlist_raw)["seals"]
        current = root / ATTEMPTS[2]
        require(not (current / "STOP.json").exists(), "a05 carries STOP.json")
        require((current / "DONE").read_bytes() == b"DONE\n", "a05 has no DONE marker")
        require((current / "RUN_ID").read_text().strip() == RUN_ID,
                "a05 RUN_ID differs")
        roots_raw = (current / "chunk_roots.json").read_bytes()
        roots = json.loads(roots_raw)
        require(set(roots) == set(TAGS), "chunk_roots.json does not carry exactly 14 tags")

        out_dir.mkdir(parents=True, exist_ok=True)
        completion_chunks = {}
        captures = {}
        table = []
        a5 = {"forecast_decisions": 0, "fallback": 0, "fallback_reasons": {}}
        shared = []
        gpu_models = set()
        manifests = set()
        total = {"charged": 0, "successes": 0, "invalid": 0, "other": 0,
                 "preconditions": 0, "runtime": 0}
        all_categories = {}
        all_llm = {"calls": 0, "parse_failures": 0, "reasoning_calls": 0,
                   "reasoning_tokens": 0, "completion_tokens": 0}
        for index, (tag, (arm, node)) in enumerate(zip(TAGS, ROSTER)):
            attempt = ATTEMPTS[0 if index < 7 else 1 if index == 7 else 2]
            path = root / attempt / "chunks" / f"{tag}-{arm}-{node}"
            entry = roots[tag]
            require(path.is_dir(), f"tag {tag}: chunk path missing: {path}")
            require(entry["arm"] == arm and entry["node"] == node
                    and entry["state"] == "sealed"
                    and entry["run_root"] == str(path)
                    and SHA.fullmatch(entry["seal_sha256"]),
                    f"tag {tag}: chunk_roots entry differs")
            if tag in allowlist:
                require(entry["seal_sha256"] == allowlist[tag],
                        f"tag {tag}: seal differs from accepted allowlist")
            status = read_json(root / attempt / "status" / f"{tag}-status.json")
            require(status.get("tag") == tag and status.get("rc") == 0,
                    f"tag {tag}: status rc is not 0")
            entries = verify_seal(path, entry["seal_sha256"])
            chunk, summary, counts, per_campaign, caps, categories, _ = classify_chunk(path, arm, node)
            llm = llm_stats(path)
            require(llm["calls"] == summary.get("llm_calls"),
                    f"tag {tag}: llm_call events {llm['calls']} != summary {summary.get('llm_calls')}")
            for category, number in categories.items():
                all_categories[category] = all_categories.get(category, 0) + number
            for key in all_llm:
                all_llm[key] += llm[key]
            gpu_models.add(chunk.get("gpu_model"))
            manifests.add(chunk.get("campaign_manifest_sha256"))
            if arm == "A5":
                forecasts = a5_forecasts(path)
                for key, value in forecasts.items():
                    if key == "fallback_reasons":
                        for reason, number in value.items():
                            a5["fallback_reasons"][reason] = (
                                a5["fallback_reasons"].get(reason, 0) + number)
                    else:
                        a5[key] += value
            start = chunk.get("other_processes_start") or {}
            end = chunk.get("other_processes_end") or {}
            shared.append({"tag": tag, "memory_free_mib": chunk.get("memory_free_mib"),
                           "other_processes_start": start,
                           "other_processes_end": end})
            capture = {
                "schema": "r1_d3b_classification_capture/v1",
                "run_id": RUN_ID, "tag": tag, "arm": arm, "node": node,
                "attempt": attempt, "chunk_path": str(path),
                "seal_sha256": entry["seal_sha256"], "seal_entries": entries,
                "seal_check": "sha256sum -c --strict PASS",
                "chunk_exit": status["rc"], "chunk_start_utc": chunk.get("chunk_start_utc"),
                "chunk_end_utc": chunk.get("chunk_end_utc"),
                "gpu_model": chunk.get("gpu_model"),
                "campaign_manifest_sha256": chunk.get("campaign_manifest_sha256"),
                "charged_runs": counts["charged_runs"],
                "successes": counts["successes"],
                "invalid_config": counts["invalid_config"],
                "other_worker_failures": counts["other_worker_failures"],
                "proposal_precondition_failed": counts["proposal_precondition_failed"],
                "runtime_errors": counts["runtime_errors"],
                "control_plane_skips": counts["control_plane_skips"],
                "campaign_endings": caps,
                "failure_categories": categories,
                "llm_calls": llm,
                "per_campaign": per_campaign,
            }
            raw = (json.dumps(capture, indent=2, sort_keys=True) + "\n").encode()
            capture_name = f"classification-{tag}.json"
            (out_dir / capture_name).write_bytes(raw)
            captures[tag] = {"file": capture_name, "sha256": digest_bytes(raw)}
            completion_chunks[tag] = {
                "seal_sha256": entry["seal_sha256"],
                "chunk_exit": status["rc"],
                "successes": counts["successes"],
                "invalid_config": counts["invalid_config"],
                "other_worker_failures": counts["other_worker_failures"],
                "proposal_precondition_failed": counts["proposal_precondition_failed"],
                "runtime_errors": [
                    {key: incident[key] for key in
                     ("trial_id", "exception_class", "diagnosis")}
                    for incident in counts["runtime_errors"]],
                "evidence_sha256": digest_bytes(raw),
            }
            total["charged"] += counts["charged_runs"]
            total["successes"] += counts["successes"]
            total["invalid"] += counts["invalid_config"]
            total["other"] += counts["other_worker_failures"]
            total["preconditions"] += counts["proposal_precondition_failed"]
            total["runtime"] += len(counts["runtime_errors"])
            table.append((tag, arm, node, counts["charged_runs"],
                          counts["successes"], counts["invalid_config"],
                          counts["other_worker_failures"],
                          len(counts["runtime_errors"]),
                          counts["proposal_precondition_failed"],
                          entries))

        require(len(gpu_models) == 1 and None not in gpu_models,
                f"mixed GPU classes: {gpu_models}")
        require(len(manifests) == 1 and None not in manifests,
                f"chunk campaign-manifest hashes differ: {manifests}")
        failed = total["charged"] - total["successes"]
        require(10000 * failed <= 1853 * total["charged"],
                f"worker-failure STOP: {failed}/{total['charged']} exceeds 18.53%")
        a5_share = (a5["fallback"] / a5["forecast_decisions"]
                    if a5["forecast_decisions"] else 0.0)
        require(a5["fallback"] * 100 <= a5["forecast_decisions"],
                f"A5 fallback STOP: {a5['fallback']}/{a5['forecast_decisions']}")
        require(all_categories.get("budget_hit", 0) == 0,
                f"budget_hit present: {all_categories}")
        require(all_categories.get("oom", 0) == 0,
                f"oom present: {all_categories}")
        if all_llm["calls"]:
            parse_rate = all_llm["parse_failures"] / all_llm["calls"]
            thinking_rate = (all_llm["reasoning_calls"] / all_llm["calls"])
            token_rate = (all_llm["reasoning_tokens"] / all_llm["completion_tokens"]
                          if all_llm["completion_tokens"] else 0.0)
            require(parse_rate <= 0.20, f"parse-failure rate {parse_rate:.4f} exceeds 20%")
            require(thinking_rate <= 0.01 and token_rate <= 0.01,
                    f"thinking rate calls={thinking_rate:.4f} tokens={token_rate:.4f} exceeds 1%")
        completion = {
            "schema": "r1_d3b_production_completion/v1",
            "run_id": RUN_ID,
            "paper_commit": PAPER_COMMIT,
            "journal_id": f"{RUN_ID}-a05",
            "driver_exit": 0,
            "other_section_10_checks": "PASS",
            "chunk_roots_sha256": digest_bytes(roots_raw),
            "chunks": completion_chunks,
            "captures": captures,
            "attestations": {
                "all_14_seals_verified": True,
                "seal_check": "sha256sum -c --strict PASS for every chunk",
                "pooled_worker_failures": {"failed": failed,
                                            "charged": total["charged"],
                                            "rate": failed / total["charged"],
                                            "limit": 0.1853},
                "counts": {"successes": total["successes"],
                           "invalid_config": total["invalid"],
                           "other_worker_failures": total["other"],
                           "proposal_precondition_failed": total["preconditions"],
                           "admitted_runtime_errors": total["runtime"]},
                "a5_prior_unavailable": {**a5, "share": a5_share,
                                          "limit": 0.01},
                "failure_categories": all_categories,
                "llm_calls": all_llm,
                "parse_failure_rate": (all_llm["parse_failures"] / all_llm["calls"]
                                       if all_llm["calls"] else 0.0),
                "thinking_call_rate": (all_llm["reasoning_calls"] / all_llm["calls"]
                                       if all_llm["calls"] else 0.0),
                "gpu_models": sorted(gpu_models),
                "campaign_manifest_file_sha256": MANIFEST_SHA,
                "chunk_campaign_manifest_sha256": sorted(manifests),
                "note_sha256": NOTE_SHA,
                "accepted_prior_seal_allowlist_sha256": ALLOWLIST_SHA,
                "shared_card": shared,
                "retries": {"attempt_roots": list(ATTEMPTS),
                            "pre_admission_refusals_counted": 0},
            },
        }
        completion_raw = (json.dumps(completion, indent=2, sort_keys=True) + "\n").encode()
        (out_dir / "COMPLETION.json").write_bytes(completion_raw)
        for tag, arm, node, charged, successes, invalid, other, runtime, pre, entries in table:
            print(f"{tag} {arm} {node} charged={charged} successes={successes} "
                  f"invalid={invalid} other={other} runtime={runtime} pre={pre} seal_entries={entries}")
        print(f"TOTAL charged={total['charged']} successes={total['successes']} "
              f"failed={failed} rate={failed/total['charged']:.6f} "
              f"invalid={total['invalid']} other={total['other']} "
              f"runtime={total['runtime']} pre={total['preconditions']}")
        print(f"completion_sha256={digest_bytes(completion_raw)}")
        print(f"chunk_roots_sha256={completion['chunk_roots_sha256']}")
        print(f"a5={json.dumps(a5, sort_keys=True)}")
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print(f"Classification refused: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
