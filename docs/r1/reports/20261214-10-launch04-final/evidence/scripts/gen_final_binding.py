#!/usr/bin/env python3
"""Render the final D.3c launch-04b binding (runtime, launch spec, addendum E2, wrapper).

Inputs are the reviewed revision-B candidate files plus the fresh TASL-7 proposer
attestation/identity.  Writes new files only; the reviewed candidate stays as evidence.
Engineering only: no lease, no model start, no campaign.
"""
import argparse
import hashlib
import json
from pathlib import Path

ADDENDUM_KEYS = {
    "schema", "note_sha256", "launch_spec_sha256", "independent_review_commit",
    "launch_id_and_fresh_attempt_root", "driver_sha256", "final_fixture_receipt_path",
    "final_fixture_receipt_sha256", "matched_suite_receipt_path", "matched_suite_receipt_sha256",
    "launch_fixture_receipt_path", "launch_fixture_receipt_sha256",
    "prior_attempts_path", "prior_attempts_sha256", "paper_file_pins_sha256",
    "harness_file_pins_sha256", "snapshot_policy_path", "snapshot_policy_sha256",
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def mapping_sha(mapping):
    payload = json.dumps(mapping, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def dump(path, payload):
    Path(path).write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--attestation", required=True)
    ap.add_argument("--identity", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--paper-commit", default="2bd42a462cd403fefda8a207b80099e4f7bbecdb")
    ap.add_argument("--driver-sha", default="83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d")
    ap.add_argument("--review-commit", default="1b3900b44527a24871e2acc354c176b3da656e3a")
    args = ap.parse_args()

    cand = Path(args.candidate)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    runtime = json.loads((cand / "runtime-04b.json").read_text())
    launch = json.loads((cand / "launch-04b.json").read_text())
    att = json.loads(Path(args.attestation).read_text())
    ident = json.loads(Path(args.identity).read_text())

    # --- attestation / identity consistency ------------------------------------------------
    assert att["schema"] == "d3c_proposer_attestation/v1", att
    assert set(att) == {"schema", "host", "gpu_uuid", "gpu_model", "base_url", "lease_path",
                        "lease_held", "pid", "model_file_sha256", "server_build_sha256",
                        "observed_utc"}, sorted(att)
    assert att["host"] == "TASL-7" and att["lease_held"] is True and att["pid"] > 0
    assert att["base_url"] == runtime["proposer"]["base_url"], (att["base_url"], runtime["proposer"]["base_url"])
    assert att["gpu_uuid"] != launch["worker"]["gpu_uuid"]
    assert att["gpu_model"] == launch["gpu_models"]["mlgym_fmnist"]
    assert att["model_file_sha256"] == ident["model_file_sha256"] == runtime["proposer_server"]["model_sha256"]
    assert att["server_build_sha256"] == ident["server_build_sha256"] == runtime["proposer_server"]["binary_sha256"]
    assert ident["model"] == runtime["proposer"]["model"] and ident["base_url"] == att["base_url"]

    att_sha = sha(args.attestation)
    ident_sha = sha(args.identity)
    runtime["proposer_attestation_sha256"] = att_sha
    runtime["proposer_identity_sha256"] = ident_sha
    argv = list(runtime["proposer_adapter"]["argv"])
    argv[argv.index("--pid") + 1] = str(att["pid"])
    runtime["proposer_adapter"]["argv"] = argv
    runtime_p = out / "runtime-04b.json"
    dump(runtime_p, runtime)
    runtime_sha = sha(runtime_p)

    launch["notes"]["smoke_runtime_sha256"] = runtime_sha
    launch_p = out / "launch-04b.json"
    dump(launch_p, launch)
    launch_sha = sha(launch_p)

    old_block = json.loads((cand / "ADDENDUM_D3C_20261213E2.md").read_text().split("```json")[-1].split("```")[0])
    assert set(old_block) == ADDENDUM_KEYS, sorted(set(old_block) ^ ADDENDUM_KEYS)
    block = dict(old_block)
    block["launch_spec_sha256"] = launch_sha
    block["paper_file_pins_sha256"] = mapping_sha(runtime["paper_file_pins"])
    block["harness_file_pins_sha256"] = mapping_sha(runtime["harness_file_pins"])
    assert block["driver_sha256"] == args.driver_sha
    assert block["independent_review_commit"] == args.review_commit
    assert block["launch_id_and_fresh_attempt_root"] == launch["notes"]["launch_id_and_fresh_attempt_root"]

    text = f"""# D.3c launch-binding addendum r5 — `d3c-smoke-20261213b` attempt 4, revision B (final change set for Gate B)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, engineering only.
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256 `{block["note_sha256"]}`.
**Launch commit.** `{args.paper_commit}`; harness `100dd560a3819853aebe2d366eca581e0bd3014a`.
**Independent reviews.** `review-20261213-d3c-combined-claude` @ `5ec5761d29eebb8a5702499056a2e714a9a092c8`
(option A, CHANGES REQUIRED), `1b3900b44527a24871e2acc354c176b3da656e3a` (M-1 ACCEPT; final driver
`83d68cce…`) and `b5209768afb8e0b97af63b085d7ab7ee47bf5009` (revision B ACCEPT with L4-1..L4-3).
Gate B on this final attempt-4 binding is requested before publication; its commit is recorded by the
coordinator when the note is published.
**Supersedes.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261213D.md` (sha256 `7abcfb20…`) for attempt 4 only; the
signed note, harness, pins, launch id, hardware class and attempt-1..3 seals are unchanged.

**Status.** Final change set for Gate B; not published. No worker lease, no sidecar, no campaign and no
protected read is part of this preparation. A fresh TASL-7 proposer was started under the `gpu0` lease
with the reviewed health adapter `02e74522…` and is bound here: attestation sha256 `{att_sha}`,
observed `{att["observed_utc"]}`, llama pid `{att["pid"]}`, GPU `{att["gpu_uuid"]}`. The adapter binds
`100.106.74.51:8096`, relays to `127.0.0.1:8095`, and is reached by the worker at the routable
`{att["base_url"]}`; the real argv is recorded in `runtime-04b.proposer_adapter.argv`. The proposer is not
restarted after this attestation. The coordinator's "D.3c launch-04 go" starts the worker only.

**Basis of this retry.** `launch-03` stopped at the driver's real-sidecar fixture cross-check
(`STOP.json` `6c86e2f7…`, seal `19b6a505…`) before any admission, campaign or model answer. The cause was a
driver/evidence-binding defect: the driver at `e277cf48` compared the real call-21 runtime/A5 fixture with
the focused call-20 synthetic/test-constant digests. It was not an interpreter or tokenizer difference and
not a scientific outcome. The signed note's `r1/c3/d3c_smoke.py` pin `d44cb10f…` is superseded by
`{args.driver_sha}` at `{args.paper_commit}`
(PLAN §10 14 Dec (b), R1-D3C-DRIVER-SUPERSESSION). The fix adds a separate `d3c_launch_fixture/v1`
receipt built offline from the same fixed E1 record call (21), runtime sigma, A5 pin digest and host-pool
tokenizer by a code path independent of the sidecar, and binds it by sha256 in this addendum. The driver
first checks fixture identity (call index, record hash, sigma, model digest) and only then compares the
four byte digests, so a mismatch names the wrong fixture instead of a generic digest error. **The receipt
guards against version drift and the wrong fixture, not against defects shared by the builder and the
sidecar.** Prior-attempt rows carry their own `paper_commit`, which must be an ancestor of the launch
commit; pins, harness commit and hardware class stay equal.

**Revision B (L4-1).** The prepared launch-04 binding passed Gate A's path and hash walk but the bound
sidecar launcher's own `verify()` refused with `wrong launch`: `runtime/d3c_sidecar_launcher.py`
(sha256 `ac192057…`) hard-codes `PAPER = e277cf48…`, the launch-03 commit. Revision B is the accepted copy
of that launcher with only that one constant changed to `2bd42a46…` (new sha256 `42086633…`; one-line
diff), and `runtime-04b` / `launch-04b` name it. The launcher is therefore deliberately **not** byte-identical
to `ac192057…`; the driver, harness, paper file pins, A5 deployment, worker runtime, cgroup scope, receipts
and prior attempts are unchanged. Revision B was independently accepted at `b5209768…`; the coordinator's
launch-binding row records the sidecar re-pin `ac192057…` → `42086633…`.

**Preparation receipts at the launch commit.** The final-fixture receipt was regenerated at
`{args.paper_commit}` on harness `100dd560` (sha256 `{block["final_fixture_receipt_sha256"]}`); the
focused lanes passed with zero skips; the matched full suite (base `8d7b1a3e`, tip
`{args.paper_commit}`) has no new FAILED/ERROR id (receipt `{block["matched_suite_receipt_sha256"]}`);
and the `d3c_launch_fixture/v1` receipt was rebuilt offline at the same commit with the trackp-gpu
interpreter on TASL-2 (sha256 `{block["launch_fixture_receipt_sha256"]}`), byte-identical to the option-A
receipt. No worker lease, GPU worker, sidecar start, campaign or protected read was used.

**Final binding (L4-2).** The launch spec is `{launch_sha}` (attempt 4, root `launch-04`); the runtime is
`{runtime_sha}`. The sidecar argv names `launch-04b.json`, `runtime-04b.json`, the fresh
`…-launch-04.json` intent, the clean `launch-04/paper` at `{args.paper_commit}`, the accepted launcher
`42086633…` and a fresh ownership token. The only paper pin that changes is `r1/c3/d3c_smoke.py`
(`83d68cce…`). `prior_attempts` binds all three sealed attempts in order, each with `paper_commit`
`e277cf48dbfa0ea811329f457e19ee3ff13c19b7`: **launch-01** (`STOP.json` `f65d58a1…`, seal `a1f287e1…`),
**launch-02** (`STOP.json` `5a3cadd6…`, seal `9b26a1f3…`) and **launch-03** (`STOP.json` `6c86e2f7…`, seal
`19b6a505…`). The final wrapper `run-launch-04b.sh` is bound by its own sha256 in the report; it takes the
published addendum SHA-256 from `ADD_SHA` at launch.

```json
{json.dumps(block, indent=2, sort_keys=True)}
```
"""
    add_p = out / "ADDENDUM_D3C_20261213E2.md"
    add_p.write_text(text, encoding="utf-8")

    wrapper = f"""#!/usr/bin/env bash
# compute/20261213-10 phase 3 - D.3c engineering smoke attempt 4 (launch-04b), after "D.3c launch-04 go".
# Stable remote name: d3c-smoke-launch-04b-20261214a.  One invocation, no retry.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
PAPER=$R/launch-04/paper
HARNESS=$R/launch-04/harness
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
LB=$R/launch-binding
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-04
LOG=$ATT/launch-04.driver.log
NOTE=$LB/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
ADD=${{ADD:-$LB/from-main-ADDENDUM_D3C_20261213E.md}}
NOTE_SHA=519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440
LAUNCH=$R/launch-binding/launch04-candidate/launch-04b.json
RUNTIME=$R/launch-binding/launch04-candidate/runtime-04b.json
LAUNCH_SHA={launch_sha}
RUNTIME_SHA={runtime_sha}
: "${{ADD_SHA:?set ADD_SHA to the published addendum E2 sha256}}"
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-04b-20261214a task=compute/20261213-10 phase=4 host=TASL-2 attempt=launch-04b"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$LAUNCH" "$RUNTIME" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || {{ echo "STOP: note hash" >&2; exit 2; }}
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || {{ echo "STOP: addendum hash" >&2; exit 2; }}
[ "$(sha256sum "$LAUNCH" | cut -d' ' -f1)" = "$LAUNCH_SHA" ] || {{ echo "STOP: launch-04b hash" >&2; exit 2; }}
[ "$(sha256sum "$RUNTIME" | cut -d' ' -f1)" = "$RUNTIME_SHA" ] || {{ echo "STOP: runtime-04b hash" >&2; exit 2; }}
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \\
  "$PY" -m r1.c3.d3c_smoke \\
    --note "$NOTE" \\
    --note-sha256 "$NOTE_SHA" \\
    --binding "$ADD" \\
    --binding-sha256 "$ADD_SHA" \\
    --launch "$LAUNCH" \\
    --runtime "$RUNTIME" \\
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-04.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
"""
    wrap_p = out / "run-launch-04b.sh"
    wrap_p.write_text(wrapper, encoding="utf-8")
    wrap_p.chmod(0o755)

    values = {
        "schema": "d3c_launch04_final_values/v1",
        "paper_commit": args.paper_commit,
        "driver_sha256": args.driver_sha,
        "independent_review_commit": args.review_commit,
        "proposer_attestation_sha256": att_sha,
        "proposer_identity_sha256": ident_sha,
        "proposer_pid": att["pid"],
        "proposer_observed_utc": att["observed_utc"],
        "runtime_sha256": runtime_sha,
        "launch_sha256": launch_sha,
        "addendum_sha256": sha(add_p),
        "wrapper_sha256": sha(wrap_p),
        "paper_file_pins_sha256": block["paper_file_pins_sha256"],
        "harness_file_pins_sha256": block["harness_file_pins_sha256"],
    }
    (out / "values.json").write_text(json.dumps(values, indent=1, sort_keys=True) + "\n")
    print(json.dumps(values, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
