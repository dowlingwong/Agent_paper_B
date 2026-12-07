"""Replay diff application at each logged incumbent. Never execute proposed code."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from autoresearch.trackg.campaign_v2_diff import correct_docstring_context, recount_hunk_headers
from autoresearch.trackg import diff_support

DIFF_SUPPORT_SHA256 = "4e07609b0e0f8f2d8b08c6bbb95161d14001c40199d25bdecdec9844003992a0"


def replay(ledger, baseline):
    counts = Counter()
    with TemporaryDirectory() as work:
        root = Path(work)
        path = root / "train.py"
        path.write_bytes(baseline.read_bytes())
        for line in ledger.read_text().splitlines():
            row = json.loads(line)
            if row["decision"] == "baseline":
                check_state(path, row)
            if "proposal" not in row:
                continue
            original = recount_hunk_headers(row["proposal"]["diff"]).text
            revised = correct_docstring_context(original, root)
            if revised != original:
                if row["runs"][0]["diff"].get("refusal") != "context_mismatch":
                    raise ValueError(f"{ledger}: corrected a proposal without a context-mismatch refusal")
                counts["corrected"] += 1
            if row["decision"] == "not_run_refused":
                counts["refused"] += 1
            # Reconstruct the observed trajectory, even if the treatment could admit a rejected proposal.
            if row["decision"] == "kept":
                patch, = diff_support.parse_unified_diff(original)
                if patch.old_path != "train.py" or patch.new_path != "train.py":
                    raise ValueError(f"{ledger}: a kept diff changed the editable scope")
                text, _ = diff_support._apply_patch(path.read_bytes().decode("utf-8"), patch)
                path.write_bytes(text.encode("utf-8"))
                check_state(path, row)
                counts["kept_states_verified"] += 1
    return counts


def check_state(path, row):
    raw = hashlib.sha256(path.read_bytes()).hexdigest()
    state = json.dumps([["train.py", raw]], separators=(",", ":")).encode()
    if hashlib.sha256(state).hexdigest() != row["runs"][0]["code_state_raw_sha256"]:
        raise ValueError(f"replayed editable code state differs at step {row['step']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("attempts", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(Path(diff_support.__file__).read_bytes()).hexdigest() != DIFF_SUPPORT_SHA256:
        raise ValueError("replay requires the pinned harness diff_support.py")
    verified = 0
    for model in ("gemma4_31b", "qwen4_35b_a3b"):
        ledgers = sorted(args.attempts.glob(f"{model}-*-r2/search/campaign_ledger.jsonl"))
        if len(ledgers) != 8:
            raise ValueError(f"{model}: expected eight original campaigns")
        total = sum((replay(path, args.baseline) for path in ledgers), Counter())
        verified += total["kept_states_verified"]
        print(model, dict(total))
    if verified != 114:
        raise ValueError(f"expected 114 recorded kept code states, verified {verified}")


if __name__ == "__main__":
    main()
