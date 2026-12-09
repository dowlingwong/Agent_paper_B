"""Reconstruct the K2 supplement from the sealed D.3b production records.

Read-only over production accounting metadata: each campaign's ``runs.jsonl``
(failure category and raw-log reference) and the referenced worker ``run.log``
failure message. It reads no metric, label, prediction or outcome value.

The output is the exact text committed as
``docs/r1/reports/d3b_admission_20261209/captures/admission-review-k2-supplement.txt``
on branch ``compute-20261210-d3b-admission-checks``.

Usage:
  python3 k2_supplement.py --classification-dir DIR --out FILE
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
from collections import Counter

TRACEBACK = "Traceback (most recent call last):"
LOCATION = re.compile(r'in "<unicode string>", line (\d+), column (\d+)')


def failure_message(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("FAILURE_MESSAGE="):
            return line[len("FAILURE_MESSAGE="):]
    return ""


def classify(log_path: str) -> tuple[str, str] | None:
    with open(log_path, encoding="utf-8", errors="replace") as handle:
        text = handle.read()
    message = failure_message(text)
    if "is not in allowed values" in message:
        return ("invalid_config", "ValueValidation:not-in-allowed-values <no-traceback>")
    if "outside allowed range" in message:
        return ("invalid_config", "ValueValidation:outside-allowed-range <no-traceback>")
    if "ParserError" in message:
        match = LOCATION.search(text)
        location = f"yaml:<unicode string>:{match.group(1)}:{match.group(2)}" if match else "<no-location>"
        return ("runtime_error", f"ParserError {location}")
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--classification-dir", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    lines: list[str] = []
    totals: Counter = Counter()
    tracebacks: Counter = Counter()
    tags = sorted(glob.glob(os.path.join(args.classification_dir, "classification-*.json")))
    for path in tags:
        tag = os.path.basename(path).split("-")[1].split(".")[0]
        record = json.load(open(path, encoding="utf-8"))
        charged = record["charged_runs"]
        successes = sum(row["successes"] for row in record["per_campaign"])
        pre = sum(row["proposal_precondition_failed"] for row in record["per_campaign"])
        counts: Counter = Counter()
        for runs in sorted(glob.glob(os.path.join(record["chunk_path"], "campaigns", "*", "runs.jsonl"))):
            for line in open(runs, encoding="utf-8"):
                row = json.loads(line)["record"]
                if row.get("execution_status") == "success":
                    continue
                if row.get("failure_category") not in {"invalid_config", "runtime_error"}:
                    continue
                log_path = row.get("raw_log_ref")
                if not log_path or not os.path.exists(log_path):
                    raise SystemExit(f"tag {tag}: missing raw log for {row.get('trial_id')}")
                with open(log_path, encoding="utf-8", errors="replace") as handle:
                    if TRACEBACK in handle.read():
                        tracebacks[tag] += 1
                key = classify(log_path)
                if key is None:
                    raise SystemExit(f"tag {tag}: unclassified failure log {log_path}")
                counts[key] += 1
        lines.append(f"S2 {tag} charged {charged} succ {successes} pre {pre}")
        for key in (("invalid_config", "ValueValidation:not-in-allowed-values <no-traceback>"),
                    ("invalid_config", "ValueValidation:outside-allowed-range <no-traceback>"),
                    ("runtime_error", "ParserError yaml:<unicode string>:6:15")):
            if counts[key]:
                lines.append(f"S2 {tag} {key[0]} {key[1]} {counts[key]}")
                totals[key] += counts[key]
    lines.append("S2 TOTALS")
    for key in (("invalid_config", "ValueValidation:not-in-allowed-values <no-traceback>"),
                ("invalid_config", "ValueValidation:outside-allowed-range <no-traceback>"),
                ("runtime_error", "ParserError yaml:<unicode string>:6:15")):
        lines.append(f"S2 {key[0]} {key[1]} {totals[key]}")
    lines.append(f"S2 Python traceback frames in any failure log: {dict(tracebacks) if tracebacks else {}}")
    text = "\n".join(lines) + "\n"
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(text)
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
