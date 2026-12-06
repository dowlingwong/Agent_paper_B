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


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def read_rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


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


def _exposure(path, digest, assign):
    """Metadata-only comparison keys from the two separately verified Phase 1 attempts."""
    if sha256(path) != digest:
        raise ValueError("Phase 1 exposure file does not match the Compute handoff digest")
    record = json.loads(Path(path).read_bytes())
    if set(record) != set(KEV_SEALS):
        raise ValueError("need exposure metadata for both frozen Kev checkpoints")
    keys, starts = set(), set()
    for arm, seal in KEV_SEALS.items():
        entry = record[arm]
        if (entry["seal_sha256"] != seal or not entry["rows"]
                or not all(len(entry[k]) == 64 and set(entry[k]) <= set("0123456789abcdef")
                           for k in ("checkpoint_manifest_sha256", "sft_rows_sha256"))):
            raise ValueError(f"{arm}: missing verified checkpoint/SFT provenance")
        splits = set()
        for pid, row in _indexed(entry["rows"]).items():
            if set(row) != {"proposal_id", "repeat_key", "split"}:
                raise ValueError(f"{arm}: exposure file must contain only IDs, repeat keys and splits")
            parts = pid.split(":")
            start = parts[1] if len(parts) == 3 else None
            expected = assign.get(start, {})
            split = row["split"]
            key = row["repeat_key"].split("|")
            if (split not in {"train", "val", "val_seen"}
                    or expected.get("split") != ("train" if split == "train" else "dev")
                    or len(key) != 3 or key[0] != expected.get("node") or not all(key)):
                raise ValueError(f"{arm}: invalid Phase 1 train/dev exposure at {pid}")
            keys.add(row["repeat_key"])
            starts.add(start)
            splits.add("train" if split == "train" else "dev")
        if splits != {"train", "dev"}:
            raise ValueError(f"{arm}: need both fit and selection exposure")
    return keys, starts


def select_rosters(rows, sweep2_train_keys, kev_keys, kev_starts):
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
            if row["key"] in sweep2_train_keys:
                reasons.append("sweep2_train_repeat")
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
    from r1.c3.analysis_guard import guard_table
    from r1.c3.features import features_hash
    from r1.c3.train import sft_data

    labels, receipt = AF.load_traindev(args.release_root, "sweep2", SWEEP2_RECEIPT)
    split = p3_split.assignment(p3_split.load_pinned(p3_split.pin_of_sha(receipt["split_sha256"])))
    kev_keys, kev_starts = _exposure(args.kev_exposure, args.kev_exposure_sha256, split)
    table_path = args.table / "proposals.jsonl"
    AF.refuse_input_path(args.table, table_path)
    guard_table(args.table, table_path)
    if sha256(table_path) != receipt["inputs"]["proposals_sha256"]:
        raise ValueError("expected the receipted Sweep 2 proposals table")
    table = AF.load_table_rows(args.table)
    proposals = _indexed(table)
    rows = AF.training_rows("sweep2", table, labels, assign=split)
    train_keys = {row["key"] for row in rows if row["split"] == "train"}
    train, dev, exclusions, overlap = select_rosters(rows, train_keys, kev_keys, kev_starts)
    D.refuse_sealed(args.index)
    if sha256(args.index) != receipt["integrity"]["completion"]["index_sha256"]:
        raise ValueError("expected the audited Sweep 2 replay index")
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
        "kev_exposure_sha256": args.kev_exposure_sha256,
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
    for flag in ("release-root", "table", "index", "paper-root", "kev-exposure", "out"):
        prep.add_argument(f"--{flag}", required=True, type=Path)
    prep.add_argument("--kev-exposure-sha256", required=True)
    scoring = commands.add_parser("score")
    scoring.add_argument("--roster", required=True, type=Path)
    scoring.add_argument("--roster-sha256", required=True)
    scoring.add_argument("--qwen4", required=True, type=Path)
    scoring.add_argument("--kev-08b", required=True, type=Path)
    scoring.add_argument("--kev-4b", required=True, type=Path)
    scoring.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args)
        return
    manifest = args.roster / "manifest.json"
    if sha256(manifest) != args.roster_sha256:
        raise ValueError("roster manifest sha256 does not match the frozen roster")
    record = json.loads(manifest.read_bytes())
    if record["schema"] != "qwen4-kev-pilot/1" or record["release_receipt_sha256"] != SWEEP2_RECEIPT:
        raise ValueError("expected a roster from the receipted Sweep 2 release")
    for name in ("train.targets.jsonl", "dev.targets.jsonl", "exclusions.jsonl"):
        if sha256(args.roster / name) != record["files"][name]:
            raise ValueError(f"{name} changed after roster freeze")
    files = (args.qwen4, args.kev_08b, args.kev_4b)
    result = score(read_rows(args.roster / "train.targets.jsonl"), read_rows(args.roster / "dev.targets.jsonl"),
                   {arm: read_rows(path) for arm, path in zip(ARMS, files)})
    result["roster_sha256"] = args.roster_sha256
    result["predictions_sha256"] = {arm: sha256(path) for arm, path in zip(ARMS, files)}
    result["exclusions"] = record["exclusions"]
    result["dev_starts_also_present_in_kev_phase1"] = record["dev_starts_also_present_in_kev_phase1"]
    with args.out.open("xb") as out:
        out.write(json_bytes(result))


if __name__ == "__main__":
    main()
