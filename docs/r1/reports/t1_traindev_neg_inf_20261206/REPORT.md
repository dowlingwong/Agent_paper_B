# T1 train/dev release rerun under the signed `neg_inf` reading

**Task ID.** `compute/20261206-07` — T1 train/dev release rerun on TASL-2
(authority: 4 Dec signed T1 cells + `R1-G5-S8-READINGS-AMENDMENT` + `R1-G5-P11-C15-NEG-INF`).

**Base and dispatch.** Published `main` = `83803af7b8ffd3bf6954673251f4e695ccb39e85`
(the Compute card's `PUBLISHED`; `main` frozen at this commit). Queue
`origin/coord/coordinator` = `3c4865df2506756d5b8ad614d381fb9065f0bb54` (card issued).
Task branch `compute-20261206-07-t1-neg-inf-rerun` (this record).

**Result: PASS — one production attempt, no STOP, no refusal, no rerun.**
`status.txt` = `DRIVER_EXIT=0`; `summary.json` is non-empty (3,340 bytes);
`receipt.stderr` is empty (0 bytes); `readers.stderr` is empty (0 bytes).

## Attempt

| Field | Value |
|---|---|
| Host / account | TASL-2 / `dowling` |
| Attempt | `t1-traindev-release-20261206-neg-inf-a1` |
| Detached session | tmux `t1-traindev-release-20261206-neg-inf-a1`, pane pid `31791` |
| Checkout | `/home/dowling/r1_tracks/t1_tasl/release-checkout-20261206-neg-inf-a1` at `83803af7` |
| Driver dir | `/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261206-neg-inf-a1` |
| Start (UTC) | `2026-12-06T14:52:11Z` (`preflight.log` START) |
| End (UTC) | `2026-12-06T14:52:49Z` (receipt `utc`); `status.txt` written 14:52:50Z |
| Elapsed | about 39 s |
| Python | 3.12.16 (attested by the driver) |
| Command | `run.sh --preflight "$PWD" "$PY" ""` (PASS), then `run.sh --run 83803af7b8ffd3bf6954673251f4e695ccb39e85` |
| Existing attempt check | fresh checkout, driver, tmux session and attempt paths absent before start |

No HTCondor job, no GPU card, no other host was used.

## Success conditions and release counts

All four card conditions hold: `status.txt` exit 0, non-empty `summary.json`, empty
`receipt.stderr`, and a verified release receipt. `evaluation_rows` is 0 (the test partition
remains unreleased).

| Count | Value |
|---|---|
| Released label rows | 703 |
| train | 487 |
| dev | 216 |
| test (sealed, not released) | 629 |
| evaluation rows | 0 |

## Public hashes (sanitized publish set)

| Artifact | SHA-256 |
|---|---|
| `status.txt` | `dd190149f7e842807c48ba43305c910a69562ee2e9970f01f7a8d1f17bc4378b` |
| `summary.json` | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| `readers-before.json` | `e1d3313918bc53fc6e461e813601f9eae015acef2319bb757fcfe1f203bbae75` |
| `readers-after.json` | `a656296a1b28f04506f8ddbe917ab419f936bf08944cc84eae2363bfc01be3eb` |
| Release `RECEIPT.json` (private) | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| Release label block (private) | `08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2` |
| `build.json` (private) | `9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4` |
| `evidence_completion.json` (private) | `8e2be370147ed0788fd044c44f5e244d396a8528e9baed09c31a0699bf42d8e3` |
| `preflight.log` (private) | `4c0c53c9fda3c7e31d47c789c87c5ea816d3781a77a72b89dde0e9efb2217204` |
| `assembly.log` (private) | `e9142d71e640c5b0fd2b42b1896de2864f6a21e620a8034d3ec046db74c740b2` |
| `release.log` (private) | `ed48b9d33b36f27b74be66eebef84214e179769346a650695bfa24e4f53d392b` |

The receipt's binding fields reproduce the signed authority: `decision_sha256`
`554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18`, `split_sha256`
`4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`, tails amendment
`edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d`, gate
`a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23`, prereg
`aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5`, eight-node
`g1b_summaries` (seven-node `945abc0a…` + Titanic `67355b66…`), and integrity PASS
`g5_assemble.verify_evidence`.

## Reader logs (binding, private; fingerprints published)

The card requires both reader logs to be reported as absolute-path fingerprints and the raw
logs kept private. The fingerprints are in `readers-before.json` / `readers-after.json`.

| Run | Before | After |
|---|---|---|
| `c3_t1_labels_20261128` | exists, 4,267 B, 6 lines, `fc9427b6…` | exists, 65,886 B, 92 lines, `2649f619…` |
| `c3_t1_labels_20261128_addendum_1` | absent, 0 B, 0 lines | exists, 12,611 B, 18 lines, `1c20fba4…` |

The raw `ACCESS_LOG.jsonl` files, the private receipt, label block, STOP text, raw command
output and the preflight/assembly/release logs remain only on TASL-2 under the attempt path.

## Procedural adaptation (review N5)

The reviewed driver's in-repo carve-out compares the two development-only Qwen4/Kev modules
(`r1/c3/train/kev_distill_pilot.py`, `r1/c3/train/qwen4_pilot.py`) to the reviewed merge
`03f9b24792d5ef7d2b42c35e9f53f2cab61cc4b4` and every other C15 path to `FIX_BASE`
`7adb9b4b0a4178486dbe833ee7b817ee0d94aa54`. That carve-out is the recorded procedural
adaptation; no signed cell or pin changed for this run.

## Checks

- Inert `--preflight` PASS from the fresh published checkout: Python 3.12.16; C15
  `authority.py` cell `70bc8238…`; sealed-reader row `bf62e64d…`; exact eight-node
  `release_row("T1","traindev")`; `neg_inf` amendment `6c7c2156…`; all eight canonical
  node-spec digests PASS; `METADATA_PREFLIGHT=PASS`.
- Production run asserted `HEAD == origin/main == 83803af7` and a clean tree before assembly.
- Post-run `git status --porcelain --untracked-files=all` in the checkout: empty.
- No repository code was changed by this task; the driver is the reviewed package. No full
  `r1/tests` suite applies to an operator run.
- Manifest verification in a fresh clone of the pushed commit is required before publication
  and is recorded in the dispatch report after the push.

## Review verdict

**Independent review required before coordinator publication.** This record is a sanitized
run receipt; Compute does not self-approve it. The card directs the coordinator to route an
independent review of the sanitized receipt before `main` is published or unfrozen.

## Decided alone

Ran the single reviewed attempt on TASL-2 because the card reserves TASL-2 only and the
preflight passed; used fresh checkout/attempt paths; kept every raw/private file on the host;
did not touch GPUs, TASL-7, Ada or the HTCondor pool; did not merge, publish or unfreeze
`main`.
