# Compute — E-INT Ada host binding receipt (compute/20261129-09 item 3)

**Task:** `compute/20261129-09` item (3) — E-INT staging under `compute/20261129-04`,
R1-PAPERC-EINT-CENSUS. Items (1) and (2) of the same card (the P.4 seal and the three remaining
arms) are reported in `reports/20261129-11-round-status.md`.

**Base:** `origin/main` `9e21df2d080d03c3057928e7b3f4c73c4de52c4f`. **Deliverable branch:**
`compute-eint-ada-staging-20261129` @ **`9c18a9ea`** (from `origin/main`).

**Result: PASS (staging only).** The exact staging block of
`paperC/docs/PAPERC_EINT_ADA_BINDING_20261129.md` ran on Ada at 05:13:04Z–05:13:06Z, CPU-only, and
wrote a verified binding receipt. No training, no census attempt, no GPU lease and no evaluation value
was read. The former blocker (the census data unreadable as `zli538`) is cleared by a verified
read-only copy made on Ada from the `dowling` account.

## Deliverable

| Item | Value |
|---|---|
| Branch / tip | `compute-eint-ada-staging-20261129` @ `9c18a9ea` |
| Record | `docs/r1/reports/paperc_eint_staging_20261129/` (`STAGING.md`, `binding-receipt.json`, `env-freeze.txt`, `SHA256SUMS`) |
| `binding-receipt.json` | sha256 `8979a730636a5b638e24fa576eac9917c382b94b06a1f06da48112fd0197f6dc` |
| `env-freeze.txt` | sha256 `796189c0e91e5779171d789a0ec731c41bb21dc28509a8f8201e3b8ecab1d25f` |
| `SHA256SUMS` | verifies both files (`sha256sum -c` PASS) |
| Data manifest | `ab7186d2b6fba9037283a59de9f071c317a98e4f43806368663d6d9e398faf51` (the published ClimbMix pin) |
| Initial weights by seed | `61005` `ba04806d…46b`; `61006` `429b4025…4d3`; `61007` `e06914ee…16b8` |
| Validation targets | `64dc14a04b64760a7a1ae07e2b774bd32a2390381405af094953ae36295fc379` |
| Python | `8a652c48c5e74e4d635e9d8d37bb075dab25c336c6b14223b7eb2e3be52171e9`; torch `2.6.0+cu124`, CUDA `12.4` |

## Host, data and environment

- Host Ada `ucrtasl`, user `zli538`, CPU-only (`CUDA_VISIBLE_DEVICES=""`).
- Code: a clean detached git worktree at `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a`
  (`git status --porcelain` empty), `/data1/zli538/paperc_eint_20261129/paper`.
- Data source `/home/dowling/r1_trackg_20261117/data/autoresearch_fixedtokens` is readable only as
  the Ada `dowling` account. I copied it read-only on Ada (963 MB, 14 files) into a fresh
  `zli538`-writable staging directory and then closed the directory to `755`; the copy root is
  `dowling`-owned and read-only and `zli538` can read it. The staging block's `verify_data` checked
  the manifest, every one of the 13 pinned files and the tokenizer before hashing.
- Interpreter: `/data1/zli538/paperc_eint_20261129/venv/bin/python`, a copy of the P.4 venv with
  `pip 26.3` bootstrapped by `uv pip install` because the P.4 venv has no `pip`; torch 2.6.0+cu124,
  pyarrow 26.0.0, tiktoken 0.12.0, numpy 2.4.4. This is the separate sealed environment the binding
  permits. Its `bin/python` resolves to the shared P.4 base interpreter
  `…/paperb_p4_20261127/uvpython/cpython-3.12.10-linux-x86_64-gnu/bin/python3.12`; the E-INT
  site-packages are the copy's own.
- Staging directory `/data1/zli538/paperc_eint_20261129/stage-20261129-a`; the exact block was run
  from the clean checkout with a fresh stage directory.

## Tests and checks

- The binding's staging block ran verbatim; `sha256sum -c SHA256SUMS` PASS.
- The loader's `verify_data` passed on the copied tree (manifest hash, all 13 file sizes and hashes,
  author revision and allowed file set).
- No `r1/` or `paperC/` code changed; no repository test suite applies to a metadata-only receipt.
- No separate review is asked for this mechanical receipt: Local's complete-smoke-spec review is the
  consumer check and the launch block's recomputed-receipt equality is the second gate.

## What happens next

Local fills `initial_weights_sha256_by_seed`, `validation_target_sha256` and
`runtime_receipt_sha256` in the smoke and development specs and reviews the complete smoke spec. Before
the authorized smoke, Compute reruns the same staging block in the launch runtime into a fresh
directory and requires the recomputed receipt to match this one; the smoke then takes one empty Ada
card under the per-card lease and records the card UUID and driver. The development census follows only
under its own reviewed spec. P.4 keeps first call on Ada; the staging needed no card.

## Running, idle and blocked

| Item | State | Next / dependency |
|---|---|---|
| P.4 `kev-4b`, `qwen3.5-0.8b-base`, `qwen3.5-4b-base` | running on Ada cards 2, 5, 6 (staging weights; card 5 loaded) | next round: seal each finished attempt |
| G.5 `mlab_imdb` `audits-wave1` | running, 14/44 units at 05:14Z | wave checks, then `campaigns-wave2` |
| E-INT | **staging PASS**, branch `9c18a9ea` | Local fills and reviews the smoke spec |
| D.3a rev 7 | with the author | signature/freeze, then step (8)/P9 |
| houseprice / P11 TASL-2 | blocked | G.5 holds TASL-2 CPUs 0–7 |
| Ada card 7 | idle | no ready Paper B card fits; reserved for D.3a |
