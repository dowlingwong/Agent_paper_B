# `compute/20261213-10` — launch-04b final change set (L4-1..L4-3): Gate A PASS, live proposer PASS, **STOP** on the prior-attempt sidecar pin

**Task.** `compute/20261213-10`, coordinator card of 14 Dec ~06:25 (`origin/coord/coordinator` `55c83254a`),
final change set after the revision-B tier-E ACCEPT `b5209768`. **Status: STOP before launch.** L4-1,
L4-2 and L4-3 are implemented and Gate A passes on the final bytes, but the driver's own value-free
binding walk stops at `_validate_prior_attempts` because revision B changes the `sidecar` pin while the
three sealed prior STOP records carry the old one. **No driver run, no campaign, no worker lease,
no sidecar start; the fresh TASL-7 proposer was released after 0.1197 GPU-h.** Engineering only.

**Base SHAs when this delivery started.** `origin/main` `dceffdd786a99481bb62b21486ad6ad9a2a82adc`;
`origin/coord/coordinator` `55c83254a5a3228ee4b9c4d6b10492f528513263`; `origin/coord/compute`
`4b6d8fb302a7a279f3b2d6c55d04c840f7ab0830`.

**Next action stated before the work.** Apply L4-1 (addendum prose), L4-2 (`run-launch-04b.sh`),
L4-3 (fresh TASL-7 proposer + attestation, real adapter argv, TASL-2 liveness), then rehash
`runtime-04b`/`launch-04b`, rerun Gate A on the final bytes and report every hash. No worker lease,
no driver run, no campaign.

## Result (five lines)

- **L4-1/L4-2/L4-3 implemented.** The addendum now describes revision B exactly (the launcher is a
  deliberate `ac192057…` → `42086633…` copy, not "byte-identical"); `run-launch-04b.sh` is written with
  the launch-04 paths and final hashes; a fresh TASL-7 proposer was started under `gpu0` with adapter
  `02e74522…`, and a fresh attestation (`bcaa5abc…`, observed `2026-12-14T05:27:38Z`, llama pid
  `3405543`) was written and bound.
- **Gate A PASS on the final bytes.** `0` failures, `61` expected paths, `32` named paths, `0`
  warnings; `sidecar.verify()` returns the launch spec and runtime at sidecar `42086633…`.
- **Live proposer preflight PASS.** The driver's `_validate_live_proposer` accepted the fresh
  attestation and the routable `http://100.106.74.50:8096/v1` endpoint (`gemma4_31b` exposed).
- **STOP — `_validate_prior_attempts` refuses the revision-B pin set.** All three sealed prior STOPs
  carry `sidecar = ac192057…`; launch-04b carries `42086633…`; the driver compares the whole `pins`
  mapping exactly. Proof: current pin → `SmokeStop: a prior STOP record has the wrong schema, launch,
  attempt, pins, or ordered coverage`; prior pin → `PASS [1, 2, 3]`. This is a pre-launch binding
  defect, not a scientific outcome. No attempt-4 root was created.
- **No launch and no idle lease.** No worker lease, driver run, campaign or protected read. The
  proposer was released at `2026-12-14T05:34:07Z` (430.8 s = 0.1197 GPU-h); a fresh attestation is
  required after the fix.

## Why it stops (the missing case in M-1)

Revision B had to change `launch-04b.pins.sidecar` because the accepted launcher `ac192057…`
hard-codes `PAPER = e277cf48…` and refuses launch commit `2bd42a46…`. The M-1 fix
(`2bd42a46`) allows each prior row's `paper_commit` to be an ancestor, but it still requires
`terminal_payload["pins"] == spec.pins` (`r1/c3/d3c_smoke.py:735-737`). The prior STOP records are
sealed with `sidecar = ac192057…`, so no launch-04b spec that binds the accepted `42086633…` launcher
can pass this check. Gate A does not call `_validate_prior_attempts`, which is why the earlier
preparation and the revision-B review did not see it; the driver's own dry walk does.

The remaining differences are only `pins.sidecar` (verified field by field for launch-01..03; harness
and every other pin are equal). The `paper_commit` rows are already `e277cf48…` and are ancestors of
`2bd42a46…`.

PLAN §10 14 Dec (b) R1-D3C-DRIVER-SUPERSESSION itself requires "pins, harness and hardware still
equal". Revision B's sidecar re-pin breaks that condition, so a coordinator supersession row for the
sidecar pin (in addition to the launch-binding addendum) is needed as well as the code disposition.
BATCH_EXECUTION §4 makes a scope/pin mismatch a freeze-and-alert exception; this report is that alert.

**Options for the coordinator (recommend A):**

- **A (recommended, code).** A minimal driver change that lets a prior row's `pins` differ only in
  `sidecar`, while still requiring every other pin, the harness, the launch id and the hardware class
  to be equal; the current sidecar file is separately hashed against `spec.pins.sidecar` in
  `validate_runtime_files`. Add a regression test (old sidecar passes, an unrelated pin change stops)
  and land it as a new launch commit with its own matched suite, receipts and M-2-style supersession.
  This is a code change, so it needs the coordinator/reviewer, not this worker's unilateral action.
- **B (binding schema).** Carry each prior row's `pins` mapping (or an explicit superseded-pin list)
  in `prior-attempts-v4` and compare row-to-terminal and row-to-current-with-declared-exceptions.
  Larger schema change; Gate A and the driver tests must change.
- **C.** Do not start a new `launch_id` with no prior attempts to get round the check; the M-1 review
  explicitly forbids dropping the machine-checked retry history.

## Final bytes and hashes

| Item | sha256 |
|---|---|
| `runtime-04b.json` | `8229824f5e078937dad7cb302deb49edc3c284edd0dd079c909b9e5f90519f9b` |
| `launch-04b.json` | `261c25b4cecc8421ed4c294a9f5da9629283c021ae350a58891d036b2f40a4cd` |
| addendum E2 | `e89d2f617a7de48a74a2038cedd8acb2e58ac382a322b6d9a8fa3e6f106b0847` |
| `run-launch-04b.sh` | `27c48c32a8851168533955f6ce8351b239a7b886c0b104137826935e274bedf2` |
| fresh proposer attestation | `bcaa5abc8bc6a16f86d727fb27225e48dbd3a378a66194544daac64ae7dbeca6` |
| proposer identity | `73fc6802a6039406326091c0b4d78fb71b44bb426bf7d8082504421b30f24bf6` |
| Gate A JSON | `e5b312b51e6c466b02a96c0616456385445497513a6fd0ce3b16b4514b39549a` |
| Gate A text | `9020b8b798f511ae3ad360ce4bc8d15e0e0abd00a6fe776c98ff14e49cfad03f` |
| `paper_file_pins_sha256` | `e5c32b48bd5656672d5c9253f5d9ecaf8a0beaa8fde3a428add90c6a515bbdd0` |
| `harness_file_pins_sha256` | `77475347dca9d73239a22fa0e83f28ded7e0751f1fd328495a745ba6ec56f4b2` |
| evidence seal | `7820ae991bd88798a8981be33281c78be4371cff6873b4ec583947e1dd4fa3fa` |
| deliverable branch | `compute-20261214-10-launch04-final` @ `d88507c1cef2be7f09cec75c34d9a6e98aa86d31` |

The final `runtime-04b` differs from the reviewed candidate only in
`proposer_attestation_sha256` `2a538b5f…` → `bcaa5abc…` and the real adapter `--pid` `3405543`;
`launch-04b` differs only in `notes.smoke_runtime_sha256`; the addendum JSON differs only in
`launch_spec_sha256`. The proposer identity hash is unchanged because the re-staged file is
byte-identical to the reviewed `73fc6802…` (one trailing newline normalised).

## Checks

| Check | Result |
|---|---|
| Gate A, final bytes | **PASS** — 0 failures / 61 expected / 32 named / 0 warnings |
| `sidecar.verify()` | PASS at `42086633…`, runtime `8229824f…` |
| Driver `_validate_live_proposer` | PASS at `http://100.106.74.50:8096/v1`; `gemma4_31b` |
| Driver dry binding walk | **STOP at `_validate_prior_attempts`** (pins.sidecar) |
| Matched full suite | not run: this change set has no code change; it becomes mandatory again after any driver fix |
| Focused lanes | not rerun: receipts at `2bd42a46` are unchanged and bound |

No code was changed in `r1/`; the deliverable is evidence, JSON bindings and the launch wrapper only.

## Review

Revision B was independently ACCEPTed at `b5209768afb8e0b97af63b085d7ab7ee47bf5009` with mandatory
L4-1..L4-3; this delivery implements all three. **Gate B / the coordinator's diff-only check cannot
proceed to publication while the prior-pins STOP stands.** An independent review of this STOP and of
the chosen fix is requested.

## Job and journal

| Job | Host | State |
|---|---|---|
| `d3c-proposer-attest-20261214a` | TASL-7 | submitted `2026-12-14T05:26:26Z`; **released** `2026-12-14T05:34:07Z`; 430.824588 s = 0.1197 GPU-h; `gpu0.lock` free, no tmux, GPU 48 MiB |

Journal events recorded before submission (`intent`) and after (`submitted`) with key
`d3c-proposer-attest-20261214a`; no other remote job was submitted. The TASL-2 worker scope
`d3c-smoke-worker-d3c-smoke-20261213b` is active, own PID `1184172` is the live tmux shell, and
`launch-04/paper` = `2bd42a46…` / `launch-04/harness` = `100dd560…` are clean (0 status lines). The
`launch-04` attempt root and intent remain absent; no worker lease is held.

## Decided alone

Released the staging proposer immediately after the STOP so the 4090 is not left idle behind a code
review, and recorded its exact held time and terminal state. Ran Gate A with absolute paths after the
relative-path invocation exposed a checker path mismatch (no check was relaxed; the absolute-path run
is the run of record). Normalised the re-staged identity's trailing newline so its hash stays the
reviewed one; re-sealed the evidence. Did not change the driver, publish anything to `main`, or start
the worker.

## Idle, running elsewhere and blocked

- **Idle:** TASL-2 (no worker lease; only the long-lived scope/tmux), TASL-7 (GPU 48 MiB, no
  proposer, no tmux), no Paper B HTCondor job (only the foreign `760341.0`).
- **Blocked:** launch-04b on the prior-attempt `pins.sidecar` check; the coordinator/reviewer must
  choose A or B (or issue a different ruling) before any new driver commit, receipts, addendum or
  launch.
- **Next round:** fetch `origin/coord/coordinator` for the disposition. If a driver fix is
  authorized, start from a new launch commit: focused + matched suite (zero SKIP), final-fixture,
  launch-fixture, new `prior-attempts-v4` if the schema changes, new runtime/launch/addendum, Gate A,
  Gate B, then a fresh proposer attestation immediately before the go. Do not reuse `bcaa5abc…`
  (proposer released) and do not launch these bytes.

## Appendix A — final addendum E2 draft (sha256 `e89d2f61…`)

````markdown
# D.3c launch-binding addendum r5 — `d3c-smoke-20261213b` attempt 4, revision B (final change set for Gate B)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, engineering only.
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256 `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`.
**Launch commit.** `2bd42a462cd403fefda8a207b80099e4f7bbecdb`; harness `100dd560a3819853aebe2d366eca581e0bd3014a`.
**Independent reviews.** `review-20261213-d3c-combined-claude` @ `5ec5761d29eebb8a5702499056a2e714a9a092c8`
(option A, CHANGES REQUIRED), `1b3900b44527a24871e2acc354c176b3da656e3a` (M-1 ACCEPT; final driver
`83d68cce…`) and `b5209768afb8e0b97af63b085d7ab7ee47bf5009` (revision B ACCEPT with L4-1..L4-3).
Gate B on this final attempt-4 binding is requested before publication; its commit is recorded by the
coordinator when the note is published.
**Supersedes.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261213D.md` (sha256 `7abcfb20…`) for attempt 4 only; the
signed note, harness, pins, launch id, hardware class and attempt-1..3 seals are unchanged.

**Status.** Final change set for Gate B; not published. No worker lease, no sidecar, no campaign and no
protected read is part of this preparation. A fresh TASL-7 proposer was started under the `gpu0` lease
with the reviewed health adapter `02e74522…` and is bound here: attestation sha256 `bcaa5abc8bc6a16f86d727fb27225e48dbd3a378a66194544daac64ae7dbeca6`,
observed `2026-12-14T05:27:38Z`, llama pid `3405543`, GPU `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`. The adapter binds
`100.106.74.51:8096`, relays to `127.0.0.1:8095`, and is reached by the worker at the routable
`http://100.106.74.50:8096/v1`; the real argv is recorded in `runtime-04b.proposer_adapter.argv`. The proposer is not
restarted after this attestation. The coordinator's "D.3c launch-04 go" starts the worker only.

**Basis of this retry.** `launch-03` stopped at the driver's real-sidecar fixture cross-check
(`STOP.json` `6c86e2f7…`, seal `19b6a505…`) before any admission, campaign or model answer. The cause was a
driver/evidence-binding defect: the driver at `e277cf48` compared the real call-21 runtime/A5 fixture with
the focused call-20 synthetic/test-constant digests. It was not an interpreter or tokenizer difference and
not a scientific outcome. The signed note's `r1/c3/d3c_smoke.py` pin `d44cb10f…` is superseded by
`83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d` at `2bd42a462cd403fefda8a207b80099e4f7bbecdb`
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
`2bd42a462cd403fefda8a207b80099e4f7bbecdb` on harness `100dd560` (sha256 `dc9f33e2a4a807223dd708db9b46799de2455d4b8df87a6953d14f42a9175059`); the
focused lanes passed with zero skips; the matched full suite (base `8d7b1a3e`, tip
`2bd42a462cd403fefda8a207b80099e4f7bbecdb`) has no new FAILED/ERROR id (receipt `d7bc47f6fc35ee924a0aeb520271c4b54853731ea07579d2b81eee6088e61429`);
and the `d3c_launch_fixture/v1` receipt was rebuilt offline at the same commit with the trackp-gpu
interpreter on TASL-2 (sha256 `b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d`), byte-identical to the option-A
receipt. No worker lease, GPU worker, sidecar start, campaign or protected read was used.

**Final binding (L4-2).** The launch spec is `261c25b4cecc8421ed4c294a9f5da9629283c021ae350a58891d036b2f40a4cd` (attempt 4, root `launch-04`); the runtime is
`8229824f5e078937dad7cb302deb49edc3c284edd0dd079c909b9e5f90519f9b`. The sidecar argv names `launch-04b.json`, `runtime-04b.json`, the fresh
`…-launch-04.json` intent, the clean `launch-04/paper` at `2bd42a462cd403fefda8a207b80099e4f7bbecdb`, the accepted launcher
`42086633…` and a fresh ownership token. The only paper pin that changes is `r1/c3/d3c_smoke.py`
(`83d68cce…`). `prior_attempts` binds all three sealed attempts in order, each with `paper_commit`
`e277cf48dbfa0ea811329f457e19ee3ff13c19b7`: **launch-01** (`STOP.json` `f65d58a1…`, seal `a1f287e1…`),
**launch-02** (`STOP.json` `5a3cadd6…`, seal `9b26a1f3…`) and **launch-03** (`STOP.json` `6c86e2f7…`, seal
`19b6a505…`). The final wrapper `run-launch-04b.sh` is bound by its own sha256 in the report; it takes the
published addendum SHA-256 from `ADD_SHA` at launch.

```json
{
  "driver_sha256": "83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d",
  "final_fixture_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch04/final-fixture-receipt.json",
  "final_fixture_receipt_sha256": "dc9f33e2a4a807223dd708db9b46799de2455d4b8df87a6953d14f42a9175059",
  "harness_file_pins_sha256": "77475347dca9d73239a22fa0e83f28ded7e0751f1fd328495a745ba6ec56f4b2",
  "independent_review_commit": "1b3900b44527a24871e2acc354c176b3da656e3a",
  "launch_fixture_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch04/launch-fixture-receipt.json",
  "launch_fixture_receipt_sha256": "b5e55caedbfea2eb60a09ed1f7e9ec236b8e60b02b6345a24d90d3e285ceb31d",
  "launch_id_and_fresh_attempt_root": "d3c-smoke-20261213b:/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-04",
  "launch_spec_sha256": "261c25b4cecc8421ed4c294a9f5da9629283c021ae350a58891d036b2f40a4cd",
  "matched_suite_receipt_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch04/matched-suite.json",
  "matched_suite_receipt_sha256": "d7bc47f6fc35ee924a0aeb520271c4b54853731ea07579d2b81eee6088e61429",
  "note_sha256": "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440",
  "paper_file_pins_sha256": "e5c32b48bd5656672d5c9253f5d9ecaf8a0beaa8fde3a428add90c6a515bbdd0",
  "prior_attempts_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/prior-attempts-v4.json",
  "prior_attempts_sha256": "0f9d8f46ccf1301d071ed8175f710f99cfc76ece9f69cd8198669109adfec3e1",
  "schema": "r1_d3c_launch_binding/v1",
  "snapshot_policy_path": "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/snapshot-policy.json",
  "snapshot_policy_sha256": "cf5a3d383edc08243e63a86901a9d65abf1632ec8b75f1bd9a8c55df785f19d9"
}
```
````

## Appendix B — `run-launch-04b.sh` full text (sha256 `27c48c32…`)

````bash
#!/usr/bin/env bash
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
ADD=${ADD:-$LB/from-main-ADDENDUM_D3C_20261213E.md}
NOTE_SHA=519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440
LAUNCH=$R/launch-binding/launch04-candidate/launch-04b.json
RUNTIME=$R/launch-binding/launch04-candidate/runtime-04b.json
LAUNCH_SHA=261c25b4cecc8421ed4c294a9f5da9629283c021ae350a58891d036b2f40a4cd
RUNTIME_SHA=8229824f5e078937dad7cb302deb49edc3c284edd0dd079c909b9e5f90519f9b
: "${ADD_SHA:?set ADD_SHA to the published addendum E2 sha256}"
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-04b-20261214a task=compute/20261213-10 phase=4 host=TASL-2 attempt=launch-04b"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$LAUNCH" "$RUNTIME" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || { echo "STOP: note hash" >&2; exit 2; }
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || { echo "STOP: addendum hash" >&2; exit 2; }
[ "$(sha256sum "$LAUNCH" | cut -d' ' -f1)" = "$LAUNCH_SHA" ] || { echo "STOP: launch-04b hash" >&2; exit 2; }
[ "$(sha256sum "$RUNTIME" | cut -d' ' -f1)" = "$RUNTIME_SHA" ] || { echo "STOP: runtime-04b hash" >&2; exit 2; }
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
  "$PY" -m r1.c3.d3c_smoke \
    --note "$NOTE" \
    --note-sha256 "$NOTE_SHA" \
    --binding "$ADD" \
    --binding-sha256 "$ADD_SHA" \
    --launch "$LAUNCH" \
    --runtime "$RUNTIME" \
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-04.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
````
