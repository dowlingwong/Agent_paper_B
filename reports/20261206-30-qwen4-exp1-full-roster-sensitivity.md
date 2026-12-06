# local/20261206-04 — full-roster Kev and train-mean sensitivity

for: compute

**Base** `f43b8e6b7a1167230f76da8b557a55d90cfc0dde`.
**Dispatch** `33a273a984fe3bfe9c3fa1089e946cd00a4f4b2c`, Exp 1 scoring addition.
**Run record** `df506897b7abe044fc31ece55d8c8110c63cee05`,
tier E **ACCEPTED WITH MAJORS** at `8369af3caeb1160b3ed1c909ba09e0c9e253ad4b` with scoring cleared.

Add this descriptive check to the existing CPU scoring handoff on deepthought. It calls
the approved Exp 1 scorer with the already staged two Kev dev files, keeping the same train-only
baseline and paired search-start bootstrap. The primary Exp 1 comparison still uses the frozen
three-model intersection. Return both aggregate outputs and their SHA-256 digests and keep
all per-proposal diagnostics on the data host. The full-roster comparison covers 181 rows and
21 starts. The primary readout will disclose the task-dependent Qwen4 coverage (18–56% invalid).

Use the same checkout, `SCORE_INPUTS` and `SCORE_OUT` as in the
[Exp 1 primary handoff](20261206-27-qwen4-exp1-scoring-handoff.md).
Check for an existing accepted full-roster result first. Execute only
on the admitted data host with the frozen roster and the accepted scorer
SHA-256 `c8c8779d2495048e0f7434d31566c3130895091f37f1fb7d5a3a268d14384ab7`.

```sh
python - "${SCORE_INPUTS:?}" "${SCORE_OUT:?}" <<'PY'
import json
from pathlib import Path
import sys

from r1.c3.train import qwen4_pilot as pilot

inputs, output = map(Path, sys.argv[1:])
roster = Path("/work/dwong/qwen4_20261206/roster-20261206")
roster_digest = "dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b"
manifest = json.loads(pilot.captured_bytes(roster / "manifest.json", roster_digest))
if (manifest["schema"] != "qwen4-kev-pilot/1"
        or manifest["release_receipt_sha256"] != pilot.SWEEP2_RECEIPT):
    raise ValueError("unexpected Sweep 2 release manifest")
files = manifest["files"]
pilot.captured_bytes(roster / "exclusions.jsonl", files["exclusions.jsonl"])
train = pilot.read_rows(roster / "train.targets.jsonl", files["train.targets.jsonl"])
dev = pilot.read_rows(roster / "dev.targets.jsonl", files["dev.targets.jsonl"])

kev = {
    "kev-0.8b": ("pred-kev-0.8b-dev.jsonl", "74e7be62098f6a16935dece5dc7f437a8d378a914f2efeace653808d750dd5f8"),
    "kev-4b": ("pred-kev-4b-dev.jsonl", "429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded"),
}
forecasts = {
    arm: pilot.read_rows(inputs / name, digest)
    for arm, (name, digest) in kev.items()
}
result = pilot.score(train, dev, forecasts)
if result["common_rows"] != 181 or result["roster_search_starts"] != 21:
    raise ValueError("Kev full-roster check requires the frozen 181 rows and 21 starts")
result.pop("decision_disagreements")
result["scope"] = "development: Kev and train mean, full frozen dev roster"
result["roster_sha256"] = roster_digest
result["predictions_sha256"] = {arm: digest for arm, (_, digest) in kev.items()}
result["exclusions"] = manifest["exclusions"]
result["dev_starts_also_present_in_kev_phase1_count"] = len(
    manifest["dev_starts_also_present_in_kev_phase1"]
)
with (output / "exp1-kev-full-roster.json").open("xb") as handle:
    handle.write(pilot.json_bytes(result))
PY
```

**Tests and decision** Reuse the published, independently accepted scorer, with no executable
branch change or new model run. The two-arm invocation and aggregate-only output boundary were
checked with a generated fixture.
