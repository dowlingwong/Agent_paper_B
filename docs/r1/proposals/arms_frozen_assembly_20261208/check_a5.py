"""Rehash Run II's A5 predict-only receipts and check coverage on the data host."""

import argparse
import json
import math
from pathlib import Path
import subprocess

from r1.c3 import arms_freeze, gate_input_builder, p3_split, release
from r1.c3.audit import _key_block
from r1.scripts.htcondor.trackp_p4 import p4_predict_only as pred


def require(condition, message):
    if not condition:
        raise ValueError(f"STOP: {message}")


def read_ref(root, ref):
    return pred.checked(pred.relative(root, ref["path"]), ref["sha256"])


def check_authority(repo, binding, recovery):
    note_ref = binding["signed_note"]
    note_bytes = read_ref(repo, note_ref)
    note = _key_block(note_bytes.decode())
    git = pred.P4.git
    main = "refs/remotes/origin/main"
    rows = release.author_rows(git(repo, "show", f"{main}:docs/r1/PLAN.md").decode())
    decision = (f"Use the signed P.4 phase-2 A5 predict-only authorization `{pred.NOTE}` "
                f"(sha256 `{note_ref['sha256']}`).")
    test_rows = {release.ROWS[tier, "test"] for tier in ("T0", "T1")}
    require(note_ref["path"] == pred.NOTE and [text for row, text in rows if row == pred.ROW] == [decision]
            and note_bytes == git(repo, "show", f"{main}:{pred.NOTE}")
            and not test_rows.intersection(row for row, _ in rows), "published predict-only authority differs")
    tolerance = float(note["dev_replay_tolerance"])
    require(note["approved"] == "true" and note["signed_by"].startswith("author, ")
            and note["run_id"] == binding["run_id"] == pred.RUN_ID
            and note["scope"] == "gate-source proposal features only; freeze before test label release"
            and note["inputs_manifest_sha256"] == binding["inputs_manifest"]["sha256"]
            and note["dev_replay_measurement_manifest_sha256"] == binding["dev_replay_measurement_manifest"]["sha256"]
            and tolerance == binding["dev_replay_tolerance"] == 0.0001
            and note["reporting_threshold_held_device_hours"] == "12", "signed run B bindings differ")
    authority = {
        "code_commit": note["code_commit"],
        "dev_replay_tolerance": tolerance,
        "inputs_sha256": note["inputs_manifest_sha256"],
        "note_sha256": note_ref["sha256"],
        "published_main": recovery["published_main"],
        "reporting_threshold_held_device_hours": 12,
        "run_id": note["run_id"],
    }
    require(all(recovery[key] == value for key, value in authority.items()
                if key != "reporting_threshold_held_device_hours"), "recovery authority differs from signed run B")
    git(repo, "merge-base", "--is-ancestor", authority["code_commit"], authority["published_main"])
    git(repo, "merge-base", "--is-ancestor", authority["published_main"], main)
    return authority


def check_replay(arm, replay, equality, measurement, recovered, receipt_hash, tolerance):
    prompt = measurement["dev_prompt_sha256"]
    error = replay["max_abs_error"]
    require(pred.P4.SHA256.fullmatch(prompt) and replay == recovered["dev_replay"]
            and replay["dev_prompt_sha256"] == prompt and equality == {
                "equal": True,
                "measurement_dev_prompt_sha256": prompt,
                "production_dev_prompt_sha256": prompt,
                "production_complete_sha256": receipt_hash,
            }
            and replay["n_compared"] == measurement["n_compared"] == 371
            and replay["absolute_tolerance"] == tolerance
            and math.isfinite(error) and 0 <= error <= tolerance, f"{arm}: development replay differs")
    return {"dev_prompt_sha256": prompt, "n_compared": replay["n_compared"], "max_abs_error": error}


def check_arm(arm, record, inputs, authority, recovered, measurement, tables, assignment, root, repo):
    entry = record["arms"][arm]
    binding = record["p4_predict_only"]
    staged = binding["arms"][arm]
    signed = inputs["arms"][arm]
    refs = {
        "complete.json": staged["completion_receipt"],
        "predictions.json": entry["predictions"],
    }
    require(("bin_logits" in staged) == (arm in pred.QWEN_ARMS), f"{arm}: bin-logit roster differs")
    if arm in pred.QWEN_ARMS:
        refs["qwen-bin-logits.json"] = staged["bin_logits"]
    for filename, ref in refs.items():
        require(ref["path"] == f"a5-predict-only/{arm}/{filename}", f"{arm}: unexpected {filename} path")
        pred.relative(root, ref["path"])

    count = signed["n_predictions"]
    pin = json.loads(read_ref(repo, signed["pin"]))
    preselect = json.loads(read_ref(repo, signed["preselect"]))
    run_pin, = pin["grid"]
    receipt = json.loads(read_ref(root, refs["complete.json"]))
    forecast = json.loads(read_ref(root, refs["predictions.json"]))
    require(receipt["schema"] == "trackp_p4_predict_only_receipt/v1"
            and receipt["arm"] == pin["freeze_arm"] == arm and receipt["authority"] == authority
            and receipt["run_pin"] == run_pin and receipt["pin"] == signed["pin"] == entry["p4_arm_pin"]
            and receipt["preselect"] == signed["preselect"] == staged["preselect"]
            and entry["preselect"] == preselect and entry["code_commit"] == authority["code_commit"]
            and type(receipt["n_predictions"]) is int
            and receipt["n_predictions"] == staged["n_predictions"] == recovered["n_predictions"] == count
            and receipt["missing_for_gate"] == []
            and refs["complete.json"]["sha256"] == recovered["complete_sha256"]
            and receipt["predictions_sha256"] == refs["predictions.json"]["sha256"] == recovered["predictions_sha256"],
            f"{arm}: completion receipt differs from the signed inputs or record")
    kernel = receipt["kernel_replay"]
    source_arm = recovered["kernel_source_arm"]
    require(type(kernel["autotune_lines"]) is int and kernel["autotune_lines"] == 0
            and kernel["source_arm"] == source_arm
            and kernel["settings_sha256"] == inputs["kernel_settings"][source_arm]["sha256"]
            and kernel["assignments"] and kernel["assignments"] == kernel["observed"],
            f"{arm}: kernel replay differs")
    summary = {"complete_sha256": refs["complete.json"]["sha256"], "n_predictions": count,
               "predictions_sha256": refs["predictions.json"]["sha256"]}
    if arm in pred.QWEN_ARMS:
        digest = refs["qwen-bin-logits.json"]["sha256"]
        require(receipt["qwen_bin_logits_sha256"] == digest == recovered["qwen_bin_logits_sha256"],
                f"{arm}: bin-logit digest differs")
        summary["bin_logits_sha256"] = digest
    if arm in pred.FULL:
        summary["dev_replay"] = check_replay(
            arm, receipt["dev_replay"], binding["dev_prompt_equality"][arm], measurement[arm],
            recovered, summary["complete_sha256"], authority["dev_replay_tolerance"],
        )
    else:
        require("dev_replay" not in receipt, f"{arm}: unexpected full-arm development replay")

    # Runbook II.2: use exactly the signed combined population, or the held-out fold.
    rows = pred.arm_rows(*tables, arm, assignment, count)
    predictions = forecast["predictions"]
    require(forecast["schema"] == pred.PREDICTIONS_SCHEMA
            and predictions.keys() == {row["proposal_id"] for row in rows}, f"{arm}: proposal coverage differs")
    gate_input_builder._rule_layer([predictions[row["proposal_id"]] for row in rows], rows)
    return summary, [ref for filename, ref in refs.items() if filename != "predictions.json"]


def check(args):
    repo = Path.cwd()
    root = args.artifact_root
    raw = pred.safe_path(repo / args.record).read_bytes()
    record = arms_freeze.parse_record(raw.decode())
    binding = record["p4_predict_only"]
    require(binding["inputs_manifest"]["path"] == pred.INPUTS, "unexpected inputs manifest")
    inputs = json.loads(read_ref(repo, binding["inputs_manifest"]))
    measurement = json.loads(read_ref(repo, binding["dev_replay_measurement_manifest"]))
    recovery_ref = binding["recovery_manifest"]
    recovery_bytes = read_ref(repo, recovery_ref)
    git = pred.P4.git
    git(repo, "merge-base", "--is-ancestor", recovery_ref["commit"], "refs/remotes/origin/main")
    require(git(repo, "show", f"{recovery_ref['commit']}:{recovery_ref['path']}") == recovery_bytes,
            "recovery manifest differs from the reviewed commit")
    recovery = json.loads(recovery_bytes)
    authority = check_authority(repo, binding, recovery)
    require(recovery["verdict"] == measurement["verdict"] == "PASS"
            and binding["arms"].keys() == inputs["arms"].keys() == recovery["arms"].keys() == pred.ARMS
            and binding["dev_prompt_equality"].keys() == measurement["arms"].keys() == pred.FULL,
            "predict-only arm or dev replay roster differs")
    pred.verify_coverage_binding(repo, inputs)
    assignment = p3_split.assignment(p3_split.load_pinned(inputs["split"]))
    tables = [pred.table(name, {**inputs["tables"][name], "table": str(path)})[0]
              for name, path in (("sweep2", args.sweep2_features), ("g5", args.g5_features))]

    summaries = {}
    refs = []
    for arm in sorted(pred.ARMS):
        summaries[arm], arm_refs = check_arm(arm, record, inputs, authority, recovery["arms"][arm],
                                             measurement["arms"], tables, assignment, root, repo)
        refs.extend(arm_refs)
    sums = "".join(f"{ref['sha256']}  {ref['path']}\n" for ref in refs).encode()
    subprocess.run(["sha256sum", "--check", "--strict", "--quiet", "-"], cwd=root, input=sums, check=True)
    with args.sums.open("xb") as stream:
        stream.write(sums)
    return {"pass": True, "record_sha256": pred.sha(raw), "run_id": authority["run_id"],
            "recovery_manifest_sha256": recovery_ref["sha256"], "supplementary_files_rehashed": len(refs),
            "supplementary_sums_sha256": pred.sha(sums), "arms": summaries}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("record", "artifact_root", "sweep2_features", "g5_features", "sums"):
        parser.add_argument(name, type=Path)
    print(json.dumps(check(parser.parse_args()), indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
