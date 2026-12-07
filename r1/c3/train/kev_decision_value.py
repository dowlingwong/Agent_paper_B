"""One-step value of frozen Kev-4B vs task-mean decisions on released Sweep 2 dev edits."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

import numpy as np

from r1.c3 import arms_freeze, rules
from r1.c3.arms import prior_moments
from r1.c3.train import metrics, qwen4_pilot as pilot

ROSTER_SHA = "dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b"
KEV_SHA = "429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded"


def outcome(run, keep, gain):
    """Compare Kev (index 0) to the task mean (index 1), in node-noise units."""
    run_k, run_b = map(int, run)
    keep_k, keep_b = map(int, keep)
    net_runs = run_k - run_b
    retained = gain * (run_k * keep_k - run_b * keep_b)
    utility = retained - 0.1 * net_runs
    if net_runs:
        group = "kev_only_runs" if run_k else "baseline_only_runs"
    elif run_k and keep_k != keep_b:
        group = "kev_only_keeps" if keep_k else "baseline_only_keeps"
    else:
        group = "agree"
    return group, [net_runs, retained, utility]


def score(train, dev, predictions, audits):
    priors = defaultdict(list)
    for row in train:
        priors[row["node"]].append(pilot.probability(row["y"]))
    baseline = {node: metrics.base_rate(ys) for node, ys in priors.items()}
    roster = pilot._indexed(dev)
    model, invalid = pilot.predictions(predictions, set(roster))
    if invalid.get("missing") or model.keys() != roster.keys():
        raise ValueError("incomplete Kev predictions")
    labels = pilot._indexed(audits)
    groups = defaultdict(Counter)
    both_run_rows = partial_label_rows = 0
    paired = defaultdict(lambda: defaultdict(list))
    for pid, row in sorted(roster.items()):
        node = row["node"]
        sigma = row["sigma_node"]
        if not np.isfinite(sigma) or sigma <= 0:
            raise ValueError("invalid noise scale")
        vectors = np.stack((model[pid], baseline[node]))
        pi, mu, tau = prior_moments(vectors, [row, row])
        run = rules.execute(pi, mu, tau, row["sigma_cmp"], 0.1 * sigma)
        keep = rules.keep(row["delta_hat"], mu, tau, row["sigma_cmp"])
        label = labels[pid]
        gain = float(label["delta_label"]) / sigma
        if not np.isfinite(gain):
            raise ValueError("invalid measured gain")
        both_run_rows += int(run.all())
        partial_label_rows += int(label["soft_parameters"]["k_label"] < 5)
        group, values = outcome(run, keep, gain)
        groups[group].update(dict(zip(("net_runs", "retained_gain", "net_utility"), values)))
        groups[group].update(rows=1, candidate_gain=gain)
        paired[node][row["instance"]].append(values)
    task, pooled, equal = pilot._estimate(paired, pilot.BOOTSTRAP_DRAWS,
                                         np.random.default_rng(pilot.BOOTSTRAP_SEED))
    return {"scope": "development, released label means, frozen 181 edits",
            "contrast": "kev-4b minus task training mean", "release_sha256": pilot.SWEEP2_RECEIPT,
            "roster_sha256": ROSTER_SHA, "prediction_sha256": KEV_SHA,
            "both_run_rows": both_run_rows, "partial_label_rows": partial_label_rows,
            "columns": ["net_runs", "retained_gain", "net_utility"], "totals_by_direction": groups,
            "paired_means_by_task": task, "pooled": pooled, "equal_task": equal}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("roster", "release_root", "kev_predictions", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    manifest = json.loads(pilot.captured_bytes(args.roster / "manifest.json", ROSTER_SHA))
    if manifest["release_receipt_sha256"] != pilot.SWEEP2_RECEIPT:
        raise ValueError("unexpected label release")
    files = manifest["files"]
    train = pilot.read_rows(args.roster / "train.targets.jsonl", files["train.targets.jsonl"])
    dev = pilot.read_rows(args.roster / "dev.targets.jsonl", files["dev.targets.jsonl"])
    if len(dev) != 181 or len({r["instance"] for r in dev}) != 21:
        raise ValueError("unexpected dev population")
    root = pilot._safe_path(args.release_root)
    part = root / "sweep2" / "traindev"
    pilot._safe_path(part / "RECEIPT.json")
    labels_path = part / "label_block.traindev.jsonl"
    if labels_path.resolve() != labels_path:
        raise ValueError("unexpected label partition alias")
    labels, _ = arms_freeze.load_traindev(root, "sweep2", pilot.SWEEP2_RECEIPT)
    result = score(train, dev, pilot.read_rows(args.kev_predictions, KEV_SHA), labels)
    counts = result["totals_by_direction"]
    if (result["both_run_rows"] != 158
            or sum(counts[g]["rows"] for g in ("kev_only_runs", "baseline_only_runs")) != 23
            or sum(counts[g]["rows"] for g in ("kev_only_keeps", "baseline_only_keeps")) != 24):
        raise ValueError("decisions differ from the frozen full-roster comparison")
    with args.output.open("xb") as output:
        output.write(pilot.json_bytes(result))


if __name__ == "__main__":
    main()
