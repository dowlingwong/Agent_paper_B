"""Replay diff application at each logged incumbent. Never execute proposed code."""
import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from autoresearch.trackg.campaign_v2_diff import correct_docstring_context, recount_hunk_headers
from autoresearch.trackg.diff_support import _apply_patch, parse_unified_diff


def replay(ledger, baseline):
    counts = Counter()
    with TemporaryDirectory() as work:
        root = Path(work)
        path = root / "train.py"
        path.write_bytes(baseline.read_bytes())
        for line in ledger.read_text().splitlines():
            row = json.loads(line)
            if "proposal" not in row:
                continue
            original = recount_hunk_headers(row["proposal"]["diff"]).text
            revised = correct_docstring_context(original, root)
            if revised != original:
                assert row["runs"][0]["diff"]["refusal"] == "context_mismatch"
                counts["corrected"] += 1
            if row["decision"] == "not_run_refused":
                counts["refused"] += 1
            # Reconstruct the observed trajectory, even if the treatment could admit a rejected proposal.
            if row["decision"] == "kept":
                patch, = parse_unified_diff(original)
                assert patch.old_path == patch.new_path == "train.py"
                text, _ = _apply_patch(path.read_text(), patch)
                path.write_text(text)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("attempts", type=Path)
    args = parser.parse_args()
    for model in ("gemma4_31b", "qwen4_35b_a3b"):
        ledgers = sorted(args.attempts.glob(f"{model}-*-r2/search/campaign_ledger.jsonl"))
        if len(ledgers) != 8:
            raise ValueError(f"{model}: expected eight original campaigns")
        total = sum((replay(path, args.baseline) for path in ledgers), Counter())
        print(model, dict(total))


if __name__ == "__main__":
    main()
