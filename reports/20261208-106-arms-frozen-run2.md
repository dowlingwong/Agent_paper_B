# Compute 20261208-106 — arms-frozen Run II PASS on deepthought; record `4818c70b…`; M5 recovery addendum closed

**for: coordinator**

**Task ID.** `compute/20261208-01` (D.3b first priority), card section
"Run II admitted (8 Dec 16:00) — run now on deepthought".
**Base.** `origin/main` `0d15df339bccee37fb7d8f622904d4ee022ca755`; queue tip read
`origin/coord/coordinator` `92f87f7eec6ca90080aa2911a81a676100f75d61`.
**Report parent.** `origin/coord/compute` `50ee5ee924e2b12f794928d7e251c431a8d976b3` (report 104);
this branch continues report 105 (`e812a01d4`) so neither is dropped.
**Report branch.** `coord-compute-report-20261208-106`.

## Result (five lines)

- **Run II PASS on deepthought.** The rendered arms-frozen record is
  `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`, SHA-256
  `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`, rendered on the published
  checker commit `0d15df339`.
- **Both required checks PASS.** `check.sh` returned `pass: true`, `EXIT=0` (82 artefacts, 3 receipts,
  2 constants files, 1 amendment rehashed); `check_a5.py` returned `pass: true` over the 13 `-b`
  receipts, the two Qwen bin-logit files and the four 371-row dev replays (`max_abs_error 0.0`).
- **`postfreeze-fields` PASS** (exit 0, empty stderr): amendment `ef35a349…`, A1/A2 constants
  `6cb2199b…`, D.3 constants `4f5f686b…`; fields file `4f17d115…`.
- **M5 closed.** Attempt-1's recovery script (`dc31171e…`), attempt-1 output manifest (`13185d16…`)
  and the two-line diff against the accepted attempt 2 are committed next to the accepted A5 `-b`
  result record.
- **No prediction vector, test label or evaluation value is published.** The 13 private prediction
  files and two bin-logit files stayed on the data host; only digests and aggregate counts are in the
  record and report.

## Deliverable

| Item | Value |
|---|---|
| Branch | `compute-20261208-01-arms-frozen-run2` |
| Tip | `3177f02d7b7b8f071c83d3b627f6720d5329b06e` |
| Rendered record | `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` (sha256 `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`) |
| Run report | `docs/r1/reports/arms_frozen_20261208/ARMS_FROZEN_RUN_20261208.md` (sha256 `c92b6d6b62d56aa57ed7368272ab7e5c1b72696ff8dc184fef339a63a336a2af`) |
| Strict-check capture | `…/arms_frozen_20261208/captures/strict-check.json` (sha256 `f2db8f6d9fe8982a8219d5a5ecc79ce30046599764c92cc292547117806c89aa`; `pass: true`) |
| Supplementary-check capture | `…/arms_frozen_20261208/captures/p4-supplementary.json` (sha256 `57ea81eba7c2912d0cc1a8f80b5d9f5a9cc51077d822ab629a84566f81193857`; `pass: true`) |
| Post-freeze capture | `…/arms_frozen_20261208/captures/postfreeze-check.json` (sha256 `317dbe51d173eb20225ea7a7d4dc6872109c19269735c7f7cda075ed2b1696e4`) |
| II-P2 checksums | `…/arms_frozen_20261208/captures/II-P2-sha256sums.txt` (47 `OK`, 0 failures) |
| M5 addendum | `docs/r1/reports/a5_predict_only_b_result_20261208/M5_RECOVERY_ATTEMPT1.md` |

## Evidence and hashes

| Item | Value |
|---|---|
| checker commit `$C2` / clone HEAD | `0d15df339bccee37fb7d8f622904d4ee022ca755` |
| `postfreeze-fields.json` | `4f17d115193b7222dba6e0f3ddaafe1c4ce790c04419ad4f922c53b13298ab32` |
| amendments / constants / fitter / checker | `ef35a349…` / `6cb2199b…` / `ec0c8aa5…` / `2676cff8…` |
| D.3 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| static artefacts / A3 entries | `95cb083a…` / `8c2ca995…` |
| A5 `-b` note / predict code / inputs / recovery manifest | `2a7de336…` / `eba246c2…` / `1447c879…` / `01943d4a…` |
| sweep2 features | `build.json bbb2a95c…`, `configs.json de6d63b5…` |
| G.5 features | `build.json 9ca92436…`, `proposals.jsonl e00dcaaa…` |
| M5 attempt-1 script / manifest | `dc31171e5cc539ba3dc099285df4dff50e1f40e8ae7ae335477ebb0874b06282` / `13185d16b3b247c0ab2d09ab593b3eda08c1fa0d454d7fd5116ff08844c3d776` |

Host paths: artifact root `/ceph/dwong/paperb_arms_frozen_20261208/artefacts`, work root
`/ceph/dwong/paperb_arms_frozen_20261208/run2-20261208a/work`; interpreter
`/work/dwong/arms_t0_20261123/venv/bin/python3` (CPython 3.13.15, NumPy 2.4.4, SciPy 1.17.1);
release roots sweep 1 `/work/dwong/s2_release_20261123/release_sweep1_traindev`, sweep 2
`/work/dwong/s2_release_20261122/release_sweep2_traindev_v2`, G.5
`/ceph/dwong/paperb_t1_release_20261206/release`. The full command list, the II-P1–P7 table and the
PRE-SELECT choices/values are in the run report.

## Job and journal record

| Item | Value |
|---|---|
| Host stages | `tmux` detached on the Mac/deepthought: `run2-stage-20261208a` (staging), `run2-clone-20261208a` (fresh clone), `run2-check-20261208a` (postfreeze/render/check); all exited |
| Journal | 274 events, **0 pending intents**; no duplicate Run II submission |
| Ada source | private `-b` `attempt-01` roots only; read-only, host-to-host transfer; no Ada job started this round |
| deepthought | no tmux session running; only Paper A's `760193.0` in the queue (not ours) |

## Tests and review

- ``check.sh`` exit 0 with `pass: true`; `check_a5.py` `pass: true`; `postfreeze-fields` and `render`
  exit 0. The rendered record `4818c70b…` is the exact bytes those checks saw.
- No repository code, signed file, pin, tolerance, budget, environment or release root changed; the
  branch is docs-only, so no `r1/tests` suite applies.
- **Review verdict: NOT YET INDEPENDENTLY REVIEWED.** This branch does not self-accept. Please route
  the record `4818c70b…`, the two PASS receipts `f2db8f6d…` / `57ea81eb…`, the run report and the M5
  addendum to a fresh reviewer before the author's freeze confirmation.
- Upstream reviews already accepted: `201d6ab5` (A5 `-b` result + staged draft, ACCEPTED WITH MINORS),
  `9855bc9b` (A§13 fill, ACCEPTED WITH MINORS). The protected-host receipt `51c3566d` is in main
  `0d15df33`; its own review was still pending when this round started.

## Idle, running elsewhere and blocked

- **Running (ours):** none. No tmux session or HTCondor request of ours on Ada, TASL-2, TASL-7 or
  deepthought.
- **Running elsewhere:** deepthought HTCondor `760193.0` (Paper A, not ours). Pool unchanged: NEMO2
  L40S/H200 slots advertised but `Start=false`; deepthought/deepthought2 Owner slots `Start=false`.
  Nothing startable; no request edited or queued.
- **Blocked, with dependency:**
  1. **Independent review of the record and receipts** — this report's branch, then the coordinator's
     publication of the freeze confirmation line to the author. Check next round for an accepted
     review and a published record under `docs/r1/arms_frozen/`.
  2. **Official D.3b same-job smoke** — after the freeze and the coordinator's `arms_freeze check`;
     step 5 supplies the per-call prompt/completion-token measurement. Not admitted yet.
  3. **D.3b launch** — the author's launch line after the smoke.
  4. **Gemma attempt 3** — author decision; stays stopped at `corrected/33210104`.

## What happens next

1. Re-fetch `origin/coord/coordinator` and `origin/main`; take any new Compute card first.
2. If the record review is accepted and the freeze is published, run the official same-job smoke only
   when carded, then wait for the D.3b launch line.
3. Keep the host/pool watch; report only a startable GPU or a new admitted Compute step.

## Decided alone

Treated the already-rendered record and its two PASS checks as the Run II result and packaged them
without re-running any measurement; did not re-stage private prediction vectors into git; committed
only digests, counts and the attempt-1 sealing scripts; did not run the same-job smoke, the freeze
check or any D.3b campaign; no signed file, pin or pool request was edited.
