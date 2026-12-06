import hashlib
import json
from pathlib import Path
import sys

att = Path(sys.argv[1])
pub = att / "public"
pub.mkdir(exist_ok=True)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def emit(name, record, private_path, source):
    record["_meta"] = {
        "source_private_sha256": sha256(private_path),
        "scorer_qwen4_pilot_sha256": "c8c8779d2495048e0f7434d31566c3130895091f37f1fb7d5a3a268d14384ab7",
        "scorer_kev_distill_pilot_sha256": "06b62af986cd779008e194b206803f0e00301c8f804f00dffa3c26e66cb068c7",
        "scoring_base": "f43b8e6b7a1167230f76da8b557a55d90cfc0dde",
        "source": source,
        "sanitized": "decision_disagreements and proposal identifiers removed",
    }
    (pub / name).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")


exp1_private = att / "exp1-score.private.json"
exp1 = json.loads(exp1_private.read_text())
exp1.pop("decision_disagreements", None)
if "dev_starts_also_present_in_kev_phase1" in exp1:
    exp1["dev_starts_also_present_in_kev_phase1_count"] = len(
        exp1.pop("dev_starts_also_present_in_kev_phase1")
    )
emit("exp1-score.json", exp1, exp1_private, "Exp 1 primary three-model intersection")

exp2_private = att / "exp2-score.private.json"
exp2 = json.loads(exp2_private.read_text())
emit("exp2-score.json", exp2, exp2_private, "Exp 2 paired distill-minus-direct dev RPS")

full_private = att / "exp1-kev-full-roster.json"
full = json.loads(full_private.read_text())
emit("exp1-kev-full-roster.json", full, full_private, "Exp 1 Kev/train-mean full-roster sensitivity")
