"""Development-only Sweep 2 roster, forecaster interchange and paired dev scorer."""
from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from itertools import combinations
import json
import math
from pathlib import Path

import numpy as np

from r1.c3 import rules
from r1.c3.arms import prior_moments
from r1.c3.labels import N_BINS
from r1.c3.train import metrics
from r1.c3.train.types import BIN_OPTIONS

SWEEP2_RECEIPT = "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c"
KEV_SEALS = {
    "kev-0.8b": "c9175e28ed2331c802ea7539d9bfe8dfaf7ff8cd513895fff36777a399db3a79",
    "kev-4b": "af34c67198fd4e4ddd2c91c0f3299d84a063e443e0ccf6c3526caa71d9b18e14",
}
ARMS = ("qwen4", *KEV_SEALS, "train_mean")
BOOTSTRAP_SEED = 20261206
BOOTSTRAP_DRAWS = 2000
TEACHER_SYSTEM = (
    "Forecast the immediate audited change from this proposed edit using only the supplied pre-execution "
    "state and edit. Return one JSON array with 12 nonnegative probability numbers in the listed order. "
    "They must sum to 1. Put no text outside the array. Bin 0 is an unchanged active configuration, "
    "not a small positive or negative change."
)


def _safe_path(path):
    from r1.c3.analysis_guard import refuse_sealed
    from r1.c3.arms_freeze import refuse_input_path
    from r1.c3.release import evidence_root

    path = Path(path).expanduser().absolute()
    refuse_sealed(path)
    refuse_input_path(path)
    for part in path.parts:
        name = part.casefold()
        if (name in {"test", "val_test", "audit", "eval", "r1_sealed"}
                or name.startswith(("test.", "test_", "eval_", "eval.", "evaluation", "label_block.", "audits."))):
            raise ValueError(f"{path}: test, evaluation and raw label paths are outside the pilot")
    if path.resolve() != path:
        raise ValueError(f"{path}: a pilot input may not traverse a symlink or parent alias")
    if evidence_root(path) is not None:
        raise ValueError(f"{path}: raw audit evidence trees are outside the pilot")
    return path


def captured_bytes(path, expected=None):
    raw = _safe_path(path).read_bytes()
    if expected is not None and hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"{path}: SHA-256 differs from the frozen input")
    return raw


def sha256(path):
    return hashlib.sha256(captured_bytes(path)).hexdigest()


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def read_rows(path, expected=None):
    return [json.loads(line) for line in captured_bytes(path, expected).splitlines() if line.strip()]


def write_rows(path, rows):
    Path(path).write_bytes(b"".join(json_bytes(row) for row in rows))


def probability(value, *, tolerance=1e-6):
    if (not isinstance(value, list) or len(value) != N_BINS
            or any(type(x) not in (int, float) or not 0 <= x <= 1 for x in value)
            or not math.isclose(sum(value), 1.0, abs_tol=tolerance, rel_tol=0.0)):
        raise ValueError("expected a normalized 12-bin probability vector")
    return np.asarray(value, dtype=float) / sum(value)


def parse_teacher(text):
    """The producer associates the returned array with the request's proposal ID."""
    return probability(json.loads(text), tolerance=1e-3).tolist()


def prompt_payload(prompt):
    return {"state": prompt.state, "proposal": prompt.proposal,
            "question": prompt.question, "options": list(prompt.options)}


def teacher_messages(prompt):
    if set(prompt) != {"state", "proposal", "question", "options"} or tuple(prompt["options"]) != BIN_OPTIONS:
        raise ValueError("expected the common Track P prompt projections and bin order")
    options = "\n".join(f"{i}. {label}" for i, label in enumerate(prompt["options"]))
    return [{"role": "system", "content": TEACHER_SYSTEM},
            {"role": "user", "content": "\n\n".join((prompt["state"], prompt["proposal"], prompt["question"], options))}]


def _indexed(rows):
    by_id = {}
    for row in rows:
        pid = row["proposal_id"]
        if not isinstance(pid, str) or not pid or pid in by_id:
            raise ValueError(f"invalid or duplicate proposal ID {pid!r}")
        by_id[pid] = row
    return by_id


def _kev_exposure(arm, seal_dir, pin_file, data_dir, assign):
    """Extract the complete exposure from the successful attempt's verified Stage S data."""
    seal = json.loads(captured_bytes(seal_dir / "SEAL_RECEIPT.json", KEV_SEALS[arm]))
    if (seal["arm"] != arm or seal["run_id"] != "trackp-p4-p1-20261122-a" or seal["stop"] is not None
            or not seal["identity_verified"] or seal["sums"] != "verified"):
        raise ValueError(f"{arm}: expected the successful, identity-verified Phase 1 seal")
    job = json.loads(captured_bytes(seal_dir / "job_record.json", seal["job_record_sha256"]))
    pin = json.loads(captured_bytes(pin_file, job["arm_pin_sha256"]))
    sft = job["data"]
    manifest = json.loads(captured_bytes(data_dir / "sft_data.json", sft["sft_data_sha256"]))
    rows_hash = manifest["rows_sha256"]
    if (job["stop"] is not None or pin["arm"] != arm or manifest["labels"]["kind"] != "label_block_partition"
            or manifest["labels"]["sweep"] != "sweep1"
            or pin["data_sft_data_sha256"] != sft["sft_data_sha256"]
            or sft["identity"]["rows_sha256"] != rows_hash
            or sft["identity"]["splits_sha256"] != manifest["splits_sha256"]
            or manifest["table"]["pin"] != "sweep1_v3"):
        raise ValueError(f"{arm}: Phase 1 arm, data or Sweep 1 provenance differs")
    checkpoint, = [r for r in pin["learning_curve"]["full"] if r["seed"] == 0]
    if (checkpoint not in pin["grid"] or checkpoint["lr"] != pin["selected_lr"]
            or pin["selected_lr"] != job["select"]["selected_lr"]
            or checkpoint["data_sha256"] != sft["sft_data_sha256"]):
        raise ValueError(f"{arm}: seed-zero full checkpoint is not bound to the selected LR and SFT data")
    keys, starts = set(), set()
    counts = Counter()
    for pid, row in _indexed(read_rows(data_dir / "rows.jsonl", rows_hash)).items():
        parts = pid.split(":")
        start = parts[1] if len(parts) == 3 else None
        expected = assign.get(start, {})
        split = row["split"]
        key = row["dup_key"].split("|")
        if (split not in {"train", "val", "val_seen"} or row["instance"] != start
                or expected.get("split") != ("train" if split == "train" else "dev")
                or row["source"] != parts[0] or len(key) != 3 or key[0] != expected.get("node") or not all(key)):
            raise ValueError(f"{arm}: invalid Phase 1 train/dev exposure at {pid}")
        keys.add(row["dup_key"])
        starts.add(start)
        counts[split] += 1
    if not counts["train"] or not counts["val"] or any(
        counts[split] != manifest["counts"][split] for split in ("train", "val", "val_seen")
    ):
        raise ValueError(f"{arm}: incomplete Phase 1 exposure counts")
    return keys, starts, {"seal_sha256": KEV_SEALS[arm], "job_record_sha256": seal["job_record_sha256"],
                          "arm_pin_sha256": job["arm_pin_sha256"], "sft_rows_sha256": rows_hash,
                          "sft_manifest_sha256": sft["sft_data_sha256"], "counts": dict(counts),
                          "checkpoint": checkpoint, "base": pin["base"],
                          "staged_weights_sha256": pin["staged_weights_sha256"]}


def _table_rows(path, digest):
    from r1.c3.analysis_guard import guard_table
    from r1.c3.arms_freeze import check_table_rows
    from r1.c3.dataset import decode_g5_proposal

    guard_table(_safe_path(path), _safe_path(path / "build.json"), _safe_path(path / "proposals.jsonl"))
    rows = [decode_g5_proposal(row) for row in read_rows(path / "proposals.jsonl", digest)]
    check_table_rows(rows)
    return rows


def select_rosters(rows, train_keys, kev_keys, kev_starts):
    train, dev, exclusions = [], [], []
    for row in sorted(rows, key=lambda row: row["proposal_id"]):
        if row["split"] not in {"train", "dev"}:
            raise ValueError("roster may only contain released train/dev rows")
        if row["node"] == "openml_wdbc":
            reason = "wdbc_sensitivity_only"
        elif row["label_kind"] != "audit" or row["soft"] is None:
            reason = "no_audited_material_target"
        elif row["split"] == "train":
            train.append(row)
            continue
        else:
            reasons = []
            if row["key"] in train_keys:
                reasons.append("pre_dup_train_repeat")
            if row["key"] in kev_keys:
                reasons.append("kev_phase1_repeat")
            if not reasons:
                dev.append(row)
                continue
            reason = "+".join(reasons)
        exclusions.append({k: row[k] for k in ("proposal_id", "node", "instance", "split")} | {"reason": reason})
    if not train or not dev or {r["node"] for r in dev} - {r["node"] for r in train}:
        raise ValueError("train/dev rosters are empty or a dev task has no training baseline")
    overlap = sorted({row["instance"] for row in dev} & kev_starts)
    return train, dev, exclusions, overlap


def prepare(args):
    from r1.c3 import arms_freeze as AF, dataset as D, p3_split
    from r1.c3.features import features_hash
    from r1.c3.gate_input_builder import repeat_key
    from r1.c3.train import sft_data

    release_root = _safe_path(args.release_root)
    release_part = release_root / "sweep2" / "traindev"
    # The existing release reader verifies receipt authority and held-out membership.
    # Check aliases on its exact two inputs without routing the allowed label filename through _safe_path.
    _safe_path(release_part / "RECEIPT.json")
    partition = release_part / "label_block.traindev.jsonl"
    if partition.resolve() != partition:
        raise ValueError("the released train/dev partition may not be a symlink")
    labels, receipt = AF.load_traindev(release_root, "sweep2", SWEEP2_RECEIPT)
    split = p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(receipt["split_sha256"])))
    kev_keys, kev_starts, kev_provenance = set(), set(), {}
    for arm, paths in zip(KEV_SEALS, (args.kev_08b, args.kev_4b)):
        keys, starts, kev_provenance[arm] = _kev_exposure(arm, *paths, split)
        kev_keys.update(keys)
        kev_starts.update(starts)
    table = _table_rows(args.table, receipt["inputs"]["proposals_sha256"])
    sweep1_table = _table_rows(args.sweep1_table, AF.SWEEP1_V3_PROPOSALS_SHA256)
    proposals = _indexed(table)
    rows = AF.training_rows("sweep2", table, labels, assign=split)
    train_keys = {row["key"] for row in rows if row["split"] == "train"}
    train_keys.update(repeat_key(row) for row in sweep1_table if split[row["instance"]]["split"] == "train")
    train, dev, exclusions, overlap = select_rosters(rows, train_keys, kev_keys, kev_starts)
    captured_bytes(args.index, receipt["integrity"]["completion"]["index_sha256"])
    _safe_path(args.paper_root)
    replay = D.sweep_replay_inputs(args.index, paper_root=args.paper_root)
    wanted = {row["proposal_id"] for row in train + dev}
    prompts = sft_data.sweep_prompts(replay, tokenizers=None, wanted=wanted)
    out = args.out
    out.mkdir(parents=True, exist_ok=False)
    for name, roster in (("train", train), ("dev", dev)):
        inputs, targets = [], []
        for row in roster:
            pid = row["proposal_id"]
            proposal = proposals[pid]
            if pid not in prompts or features_hash(prompts[pid][1]) != features_hash(row["features"]):
                raise ValueError(f"{pid}: replayed features do not match the audited proposal table")
            fields = {k: row[k] for k in ("proposal_id", "node", "instance")}
            inputs.append(fields | {"prompt": prompt_payload(prompts[pid][0])})
            target = fields | {"y": row["soft"].tolist()}
            if name == "dev":
                delta = proposal["delta_hat"]
                if not math.isfinite(delta):
                    raise ValueError(f"{pid}: non-finite observed trial delta")
                target |= {"delta_hat": delta, "sigma_node": row["sigma_node"], "sigma_cmp": proposal["sigma_cmp"]}
            targets.append(target)
        write_rows(out / f"{name}.inputs.jsonl", inputs)
        write_rows(out / f"{name}.targets.jsonl", targets)
    write_rows(out / "exclusions.jsonl", exclusions)
    (out / "manifest.json").write_bytes(json_bytes({
        "schema": "qwen4-kev-pilot/1", "release_receipt_sha256": SWEEP2_RECEIPT,
        "kev_phase1": kev_provenance,
        "rows": {"train": len(train), "dev": len(dev)},
        "search_starts": {"train": len({r["instance"] for r in train}), "dev": len({r["instance"] for r in dev})},
        "dev_starts_also_present_in_kev_phase1": overlap,
        "exclusions": dict(Counter(r["reason"] for r in exclusions)),
        "files": {p.name: sha256(p) for p in sorted(out.iterdir())},
    }))


def predictions(rows, expected):
    by_id = _indexed(rows)
    if by_id.keys() - expected:
        raise ValueError("prediction contains an ID outside the specified roster")
    valid, invalid = {}, Counter()
    for pid, row in by_id.items():
        if set(row) == {"proposal_id", "probabilities"}:
            try:
                valid[pid] = probability(row["probabilities"])
            except ValueError:
                invalid["invalid_vector"] += 1
        elif set(row) == {"proposal_id", "invalid"} and row["invalid"] in {
            "invalid_output", "request_failed", "truncated"
        }:
            invalid[row["invalid"]] += 1
        else:
            raise ValueError(f"{pid}: unrecognized prediction row contract")
    invalid["missing"] = len(expected - by_id.keys())
    return valid, dict(invalid)


def _estimate(values, draws, rng):
    """Joint, within-task start resamples with intact arm pairing and unequal start sizes."""
    node_draws, node_sizes, node_stats = {}, {}, {}
    for node, groups in sorted(values.items()):
        starts = sorted(groups)
        sums = np.array([np.sum(groups[start], axis=0) for start in starts])
        counts = np.array([len(groups[start]) for start in starts])
        samples = rng.integers(len(starts), size=(draws, len(starts)))
        node_sizes[node] = counts[samples].sum(axis=1)
        node_draws[node] = sums[samples].sum(axis=1)
        node_stats[node] = (sums.sum(axis=0), int(counts.sum()), len(starts))
    def summarize(point, samples):
        return {"estimate": point.tolist(), "ci95": np.quantile(samples, (0.025, 0.975), axis=0).T.tolist()}

    result = {
        node: summarize(total / n, node_draws[node] / node_sizes[node][:, None])
        | {"rows": n, "search_starts": starts}
        for node, (total, n, starts) in node_stats.items()
    }
    all_sums, all_sizes = sum(node_draws.values()), sum(node_sizes.values())
    sums = np.stack([row[0] for row in node_stats.values()])
    sizes = np.array([row[1] for row in node_stats.values()])
    equal_samples = np.mean([node_draws[n] / node_sizes[n][:, None] for n in node_draws], axis=0)
    return result, summarize(sums.sum(axis=0) / sizes.sum(), all_sums / all_sizes[:, None]), summarize(
        np.mean(sums / sizes[:, None], axis=0), equal_samples)


def score(train_rows, dev_rows, forecasters, *, draws=BOOTSTRAP_DRAWS):
    train, dev = _indexed(train_rows), _indexed(dev_rows)
    if train.keys() & dev.keys() or {r["instance"] for r in train_rows} & {r["instance"] for r in dev_rows}:
        raise ValueError("overlapping train and dev roster")
    training = defaultdict(list)
    for row in train.values():
        training[row["node"]].append(probability(row["y"]))
    base = {node: metrics.base_rate(ys) for node, ys in training.items()}
    models, coverage = {}, {}
    for arm, rows in forecasters.items():
        models[arm], failures = predictions(rows, set(dev))
        coverage[arm] = {"valid": len(models[arm]), "invalid_or_missing": failures,
                         "valid_by_task": dict(Counter(dev[pid]["node"] for pid in models[arm]))}
    models["train_mean"] = {pid: base[r["node"]] for pid, r in dev.items()}
    common = set(dev).intersection(*models.values())
    if not common:
        raise ValueError(f"no common valid dev predictions: {coverage}")
    arms = tuple(models)
    pairs = list(combinations(range(len(arms)), 2))
    names = [*arms, *(f"{arms[i]} - {arms[j]}" for i, j in pairs)]
    values = defaultdict(lambda: defaultdict(list))
    diagnostics = defaultdict(Counter)
    changes = []
    for pid in sorted(common):
        row = dev[pid]
        vectors = np.stack([models[arm][pid] for arm in arms])
        scores = metrics.rps(vectors, probability(row["y"]))
        values[row["node"]][row["instance"]].append([*scores, *(scores[i] - scores[j] for i, j in pairs)])
        pi, mu, tau = prior_moments(vectors, [row] * len(arms))
        execute = rules.execute(pi, mu, tau, row["sigma_cmp"], 0.1 * row["sigma_node"])
        keep_if_run = rules.keep(row["delta_hat"], mu, tau, row["sigma_cmp"])
        for i, j in pairs:
            count = diagnostics[f"{arms[i]} vs {arms[j]}"]
            run_change = bool(execute[i] != execute[j])
            both_run = bool(execute[i] and execute[j])
            keep_change = bool(both_run and keep_if_run[i] != keep_if_run[j])
            count.update({"paired_rows": 1, "run_disagreements": run_change,
                          "both_run": both_run, "keep_disagreements_given_both_run": keep_change})
            if run_change or keep_change:
                changes.append({"proposal_id": pid, "left": arms[i], "right": arms[j],
                                "run_disagreement": run_change, "keep_disagreement_given_both_run": keep_change})
    task, pooled, equal = _estimate(values, draws, np.random.default_rng(BOOTSTRAP_SEED))
    return {"label_status": "development", "columns": names, "coverage": coverage, "roster_rows": len(dev),
            "roster_search_starts": len({r["instance"] for r in dev.values()}), "common_rows": len(common),
            "roster_by_task": {node: {"rows": sum(r["node"] == node for r in dev.values()),
                                     "search_starts": len({r["instance"] for r in dev.values() if r["node"] == node})}
                               for node in sorted({r["node"] for r in dev.values()})},
            "by_task": task, "pooled": pooled, "equal_task": equal, "decision_diagnostics": diagnostics,
            "decision_disagreements": changes, "bootstrap_draws": draws, "bootstrap_seed": BOOTSTRAP_SEED}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prep = commands.add_parser("prepare")
    for flag in ("release-root", "table", "sweep1-table", "index", "paper-root", "out"):
        prep.add_argument(f"--{flag}", required=True, type=Path)
    for arm in ("kev-08b", "kev-4b"):
        prep.add_argument(f"--{arm}", required=True, type=Path, nargs=3, metavar=("SEAL_DIR", "PIN", "SFT_DATA"))
    scoring = commands.add_parser("score")
    scoring.add_argument("--roster", required=True, type=Path)
    scoring.add_argument("--roster-sha256", required=True)
    for arm in ("qwen4", "kev-08b", "kev-4b"):
        scoring.add_argument(f"--{arm}", required=True, type=Path)
        scoring.add_argument(f"--{arm}-sha256", required=True)
    scoring.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args)
        return
    record = json.loads(captured_bytes(args.roster / "manifest.json", args.roster_sha256))
    if record["schema"] != "qwen4-kev-pilot/1" or record["release_receipt_sha256"] != SWEEP2_RECEIPT:
        raise ValueError("expected a roster from the receipted Sweep 2 release")
    train = read_rows(args.roster / "train.targets.jsonl", record["files"]["train.targets.jsonl"])
    dev = read_rows(args.roster / "dev.targets.jsonl", record["files"]["dev.targets.jsonl"])
    captured_bytes(args.roster / "exclusions.jsonl", record["files"]["exclusions.jsonl"])
    files = (args.qwen4, args.kev_08b, args.kev_4b)
    digests = (args.qwen4_sha256, args.kev_08b_sha256, args.kev_4b_sha256)
    result = score(train, dev, {arm: read_rows(path, digest)
                               for arm, path, digest in zip(ARMS, files, digests)})
    result["roster_sha256"] = args.roster_sha256
    result["predictions_sha256"] = dict(zip(ARMS, digests))
    result["exclusions"] = record["exclusions"]
    result["dev_starts_also_present_in_kev_phase1"] = record["dev_starts_also_present_in_kev_phase1"]
    with args.out.open("xb") as out:
        out.write(json_bytes(result))


if __name__ == "__main__":
    main()
