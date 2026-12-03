# Independent review — Paper C digits E2 relevance pilot a03 completed result and seal (2026-12-03)

- **Reviewer.** Fresh independent reviewer (`reviewer-a03`), delegated read-only. I did not write the
  record, its captures, the runner, the launcher or the code under test. No run, retry, edit of the
  reviewed deliverable, signal, push, delete or remote write was performed. `deepthought2` was inspected
  only with read-only commands
  (`ls`, `stat`, `sha256sum`, `find`, `ps`, `ss`, `nvidia-smi`, `git rev-parse`/`git status`, `cat` of
  metadata files and aggregate JSON). No audit-file value, label value or campaign ledger row is
  reprinted here. Only this review file was written; nothing was committed.
- **Deliverable.** `docs/r1/reports/e2_a03_result_20261203/RECORD.md` sha256
  `fb405b72513e015e7d787901b388f6ef7663ee5f1e0be31a29038b3a13abd185`, plus
  `docs/r1/reports/e2_a03_result_20261203/captures/` (`CAPTURES_SHA256SUMS` sha256
  `b8230bcfe9129a4196852825a8009c77bdfd547a0abce5b1b011618bfc85f468`).
- **Branch/base.** `compute-20261203-05-e2-a03-result` at
  `43f5fa767adb945d35385ae6d060e5923e2e39a9`; parent and `origin/main` are both
  `2946073aeb3a884d04cf0c72c4b614f217ec624d`, so the branch is exactly main plus the record.
- **Authority read on this branch.** `docs/r1/authorizations/paperc_digits_e2_pilot_a03_20261202.md`,
  `docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json`, `canon/COMPUTE.md`,
  `canon/agents/compute/SOUL.md`, and `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`.

## 1. What I verified and how

I re-derived every authority hash from `origin/main` and from the checked-out branch, re-hashed every
committed capture, parsed the frozen `summary.json` and `charge_accounting.json` and compared each field
the record reports, recomputed every file hash in the remote `SEAL_RECEIPT.json` map, and read the
runner/launcher/cleanup metadata on `deepthought2`. The remote seal query was read-only and succeeded;
no absence is inferred from a failed query.

## 2. Authority — PASS

| Item | Recorded / required | Verified value |
|---|---|---|
| Signed note | `11124e32256d11530686fba75120a36cd591ff0dd8ca3274067a05b245b43ec7` | same, both in the branch and `git show origin/main:docs/r1/authorizations/paperc_digits_e2_pilot_a03_20261202.md \| sha256sum`; note has `approved: true`, attempt `20261201T1430Z-a03` |
| Spec | `4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088` | same, branch and `origin/main` |
| Binding review | `d811a67b13c4c9188f37b9c1dcd0281c01b9e0717ab6266fda626a845f36ea9e` (ACCEPTED) | same; file line 7 `Verdict: ACCEPTED` |
| Preflight binding | `683f2d9e18fad19de20036605c2bbad5086b53cd02e25ddd71931ae7ee6cb13d` (attempt 6, ACCEPTED) | same; file line 5 `Verdict: ACCEPTED` |
| Launch bundle | `compute-20261203-03-e2-a03-launch` @ `09ce906c` (review final `ACCEPTED` at `0c030297`) | `09ce906ce6ab762f4bbd2698d96445aaf30c3631` is an ancestor of the reviewed branch; `0c030297aa039ba0b533b6231d5423d0b7d724b4` is the review merge and its tree contains the R2 review ending `VERDICT: ACCEPTED` |
| Executable checkout | `b4f14a2b0b2c6ab23d5545302c7355848d5ceb3f`, tracked-clean at `/ceph/dwong/paperc_a03_20261202/paper` | `git rev-parse HEAD` = `b4f14a2b…`; `git status --porcelain` = 0 lines |
| Harness | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`, clean at `/work/dwong/paperb/src/autoresearch_harness` | same; dirty lines = 0 |
| Launcher | `run_a03.sh` sha256 `8b08cdd80ee908bbbe7f16b3c1f8a73d883333176fdce990ec20cd61196f6d6c` | same for the committed capture and `/ceph/dwong/paperc_a03_20261202/prod/run_a03.sh` |
| Authorization receipt | note digest `11124e32…` | sealed-tree `authorization.json` contains `{"sha256":"11124e32256d11530686fba75120a36cd591ff0dd8ca3274067a05b245b43ec7"}` |
| Worker runtime | package list `a089bbf1…16d3` | pinned in the spec's `expected_worker.package_list_sha256`; not independently re-derived from a package-list file (the launch bundle's accepted preflight carries it) |
| Proposer | card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, server `3817477`, watcher `3817855` | matches the launch record and the live/settlement metadata |

No authority hash or binding is misstated.

## 3. Seal — PASS

Remote path `/ceph/srv/dwong/paperb/paperc_digits_e2/20261201T1430Z-a03`.

- `SEAL_RECEIPT.json` sha256 `a791b84bbd3c4ca64e6be25ab603fc0a8a42ea7d073c5b5e8e8561578bb7c670`,
  size 95,790 B. The receipt has exactly one top-level key, `sha256`, with **749** entries
  (612 distinct digests). The sealed tree has 750 files including the receipt, so the receipt does not
  hash itself and the 749 hashed paths account for the rest.
- I recomputed all **749** receipt entries on the host: 0 missing, 0 mismatched. The seal therefore
  verifies as a whole, not only for the selected files.
- Re-hashed captured objects against both the receipt map and the live files:

| Object | sha256 | Result |
|---|---|---|
| `SEAL_RECEIPT.json` | `a791b84bbd3c4ca64e6be25ab603fc0a8a42ea7d073c5b5e8e8561578bb7c670` | receipt hash matches live and capture |
| `summary.json` | `f5f0bf86491980b72040a3fb0edce2de14f59e4e7f4691023c5f0cc9f0919045` | receipt entry, live and capture all equal |
| `manifest.json` | `c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265` | receipt entry, live, capture and the note's canonical roster all equal |
| `charges.jsonl` | `b67d1c582ca3a2a2889c1dceefc3d36e7ccf0e6f889321f94633a28240f766c9` | receipt entry, live and local capture equal |
| `charge_accounting.json` | `c69f4c09cbc4fa18c42bcb2bc389049d938ee3cfa81aed37ea648ae326dd122a` | receipt entry, live and capture all equal |
| `spec.json` | `4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088` | receipt entry, live, capture and signed spec all equal |

- Seal birth/mtime is `2026-12-03T16:20:41.459Z` (server local `17:20:41.459 +0100`); `summary.json`
  was born at `16:20:41.219Z` and `charge_accounting.json` was written at `16:20:40.866Z`, so the
  receipt was written last, after the result files, consistent with the original note's sealing rule.
- No `STOP.json` exists anywhere under the sealed tree (or under the unsealed output root); `summary.json`
  is present and non-empty.

## 4. Readout — PASS, exactly the frozen summary and nothing wider

I parsed `captures/summary.json` and checked each value the record reports. All match:

| Record field | Frozen value | Match |
|---|---|---|
| `coverage_complete` | `true` | yes |
| `disposition` | `relevance pass` | yes |
| `exclusions` | `{}` | yes |
| `missing_forecasts` | `0` | yes |
| `roots` | 60 root objects, seeds `s54000`–`s54059` | yes (the record's `60` is the count) |
| `root_coverage` | `[60,60]` | yes |
| `zero_eligible_roots` | `0` | yes |
| `root_end_counts` | `{"candidate_run_cap": 60}` | yes; every root has `end=candidate_run_cap`, 20 candidate runs and 20 eligible rows |
| `bands.any_within_widest_band` | `true` | yes |
| `bands.status` | `89.7% [87.5%, 91.5%] of 1200 eligible rows within 1.0 sigma` | yes, same values (record uses spaces and `σ`) |
| band shares (0.25/0.5/1.0 σ) | 0.6016666666666667 / 0.7408333333333333 / 0.8966666666666666 | yes; record's 60.17/74.08/89.67 % is the correct rounding |
| 1.0 σ interval | `0.8747437898860876`–`0.9151248102262942` | yes; record's 87.5–91.5 % is the correct rounding |
| `stakes.median` | `0.5475613556825564` | yes |
| `stakes.interval` | `[0.4633223102692251, 0.6107444199905097]` | yes |
| stakes draws/edges/frame/undefined | 9,999 / 202 / 60 / 0 | yes |
| `post_first_median_sigma_d` | `0.3369713026451403` | yes |
| `frozen_c1_regret_sigma_d` | `0.137205` | yes |

The per-root aggregate sums also reproduce from `summary.json`: manager calls 1,200, candidate runs
1,200, audit runs 2,620, CPU executions 3,880, start runs 60.

**Scope wording.** The record says in terms: "This record reports the frozen result; it does not decide
the Paper C core comparison"; "This is the pilot's declared readout at its 60-root scope. It is not a
D.3 closed-loop result, does not change the offline gate, and does not by itself authorise a different
Paper C design." Nothing in the record claims a D.3 result, a gate result, a test/held-out read, or a
Paper C core decision. The `relevance pass` wording is the statement the original pilot note defines
("A relevance pass returns to the coordinator for the next decision"), not a new claim.

## 5. Charges — PASS on the numbers; the ledger's line count is not stated in the record

`charge_accounting.json` (hash `c69f4c09…`) records `claimed == completed` and
`outside_completed_roots` all zero:

| Class | Claimed | Completed | Outside |
|---|---:|---:|---:|
| manager calls | 1,200 | 1,200 | 0 |
| candidate runs | 1,200 | 1,200 | 0 |
| CPU executions | 3,880 | 3,880 | 0 |
| audit runs | 2,620 | 2,620 | 0 |
| start runs | 60 | 60 | 0 |

The a03 caps are 4,386 manager calls and 12,515 CPU executions; 1,200 and 3,880 are below both, so
neither binds. `charges.jsonl` (hash `b67d1c58…`, 422,746 B) has **5,080** physical lines, not 3,880.
The tally by `operation` is exact and reconciles: 1,200 `manager_calls` + 1,200 `candidate_runs` +
2,620 `audit_runs` + 60 `start_runs` = 5,080; the 3,880 CPU-execution figure is
1,200 + 2,620 + 60. There is no unexplained charge class. The record gives the 3,880 CPU-execution
count and the file size but does not state the 5,080-line composition (finding F2).

## 6. Completion, seal timing and cleanup — PASS

- Launcher log `/ceph/dwong/paperc_a03_20261202/logs/a03-prod.log`:
  `PREFLIGHT_PASS` and `DISPATCH_RECHECK_PASS` at `2026-12-03T13:22:55Z`; `RUNNER_EXIT rc=0` at
  `2026-12-03T16:20:41Z`; `CLEANUP start rc=0` immediately after; `CLEANUP done` at
  `2026-12-03T16:20:44Z`.
- First root `s54000`: `result.json` mtime `13:27:43.187Z` (record: `13:27:43Z`). Last root `s54059`:
  `result.json` mtime `16:20:40.865Z` (record: `16:20:40Z`). Elapsed 13:22:55→16:20:41 = 2 h 57 m 46 s.
- `SEAL_RECEIPT.json` birth `16:20:41.459Z`, after the result files and within the completion second;
  the cleanup is after it. The seal was created at/after the run's completion, not before it.
- `prod/receipts/stop_capture.txt` sha256
  `dc906b2d938eaa19bb751c817a4ff693b0149ea054a9d38541cbb36ccefa2ae4`, timestamp
  `2026-12-03T16:20:44Z`: `=== our procs ===` empty; port `18095` `CLOSED`; `gpu0.lock` `FREE`;
  card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa` at `0 MiB`; card 1
  `GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279` at 13,607 MiB, with compute app pid `847292`
  (13,598 MiB). `ps` shows pid `847292` belongs to another user (`bmaier`) and still exists; the
  review-time read-only check also shows card 0 free, `gpu0.lock` free, no `llama-server`,
  `e2_route_watch.py` or `e2_pilot_run`, and port 18095 closed. The foreign process was not touched.
- The record's separate sentence about a later check at `16:22Z` has no capture in the deliverable
  (finding F3). The captured `16:20:44Z` stop and the review-time state support the same conclusion.

## 7. No rerun, no new submission, no sealed/test read

The record explicitly says the result is the pilot readout only, that no new remote submission was made
to complete the record, that the seal was produced by the signed runner and not by a second launch, and
that it did not read or print campaign ledger content beyond the declared summary fields. The launch
record's one stopped precondition start at `13:20:06Z` (rc=2, no runner, server, watcher, GPU allocation
or output path) is disclosed in the launch bundle, and the reviewed run is the `13:20:38Z` start. I
found no claim of a rerun, a resumed attempt, a new submission, or a sealed/test partition read. No
audit or label value appears in the record.

## 8. Findings

- **F1 — MAJOR. `captures/charges.jsonl` is not in the committed deliverable.** `RECORD.md` §6 says
  `charges.jsonl` (422,746 B) is included "so the independent reviewer can recompute the charge
  reconciliation … without a remote read", and `captures/CAPTURES_SHA256SUMS` (sha256
  `b8230bcf…f468`) lists it. But `git ls-tree -r HEAD` shows only seven files under
  `docs/r1/reports/e2_a03_result_20261203/`: `RECORD.md` plus six files in `captures/`
  (`CAPTURES_SHA256SUMS`, `SEAL_RECEIPT.json`, `charge_accounting.json`, `manifest.json`, `spec.json`,
  `summary.json`), with **no `charges.jsonl`**;
  `.gitignore:49` (`*.jsonl`) ignores it. A `git archive HEAD` of the deliverable followed by
  `sha256sum -c CAPTURES_SHA256SUMS` exits **1** with `sha256sum: charges.jsonl: No such file or
  directory`; the other five captures verify. The local/remote bytes are correct
  (`b67d1c582ca3a2a2889c1dceefc3d36e7ccf0e6f889321f94633a28240f766c9`, 422,746 B), so this is a
  packaging defect, not a data defect. **Exactly what must change:** force-add the file
  (`git add -f docs/r1/reports/e2_a03_result_20261203/captures/charges.jsonl`), commit it, and confirm
  that an archive of the new tip passes `sha256sum -c CAPTURES_SHA256SUMS` with exit 0. This is the
  same fix the accepted launch bundle used for the gitignored `preflight.out` at `09ce906c`.
- **F2 — MINOR. The record does not state the ledger's 5,080-line composition.** `charges.jsonl` has
  5,080 lines because it carries all classes: 1,200 manager-call charges plus 3,880 CPU-execution
  charges (2,620 audit + 1,200 candidate + 60 start). This reconciles exactly, but the record only gives
  the 3,880 CPU count and the 422,746-B file size, so a reader can mistake 3,880 for the ledger line
  count. Add one sentence to §2 or §6 giving the 5,080-line operation tally. No number changes.
- **F3 — MINOR. The `16:22Z` later check is uncaptured.** `RECORD.md` §5 says a later read-only check
  at `16:22Z` found the same clean state, but the only cleanup capture in the deliverable is the
  `16:20:44Z` `prod/receipts/stop_capture.txt` (sha256
  `dc906b2d938eaa19bb751c817a4ff693b0149ea054a9d38541cbb36ccefa2ae4`); there is no `16:22Z`
  capture. The review-time state (card 0 free, lease free, no Paper C process, port closed) supports
  the conclusion, but the specific timestamp is a number without its capture. Cite the capture or drop
  the timestamp.

## 9. Verdict

The authority, seal, readout, charge arithmetic, completion and cleanup claims are otherwise exact: all
749 receipt entries verify, all six selected digests match the live seal and the captured bytes, the
60-root readout matches `summary.json` field for field, and the record stays within the pilot scope. It
is **not accepted as a durable deliverable** until the missing charge-ledger capture is committed, so a
fresh checkout of the branch can verify its own capture manifest.

VERDICT: NOT ACCEPTED

## Re-check at 5df6fa0e

**Scope.** Re-checked the reviewed branch at `5df6fa0e4dc0b3996384a804c4ee0dfeaa57d799`
(`compute-20261203-05-e2-a03-result`), whose parent is the previously reviewed
`43f5fa767adb945d35385ae6d060e5923e2e39a9`. The tip changes exactly `RECORD.md` (+6/−4 lines,
wording only), adds `captures/charges.jsonl` (5,080 lines), and adds this review file (197 lines). The
new `RECORD.md` hashes to `b703309218fd88906f97bcfa84a7cb8bb557687edc5057ca33b5918087cab45c`. I
re-ran the archive test, re-hashed the committed captures, re-parsed `summary.json` and
`charge_accounting.json`, and re-read the remote seal and cleanup metadata read-only. No remote state
was modified and nothing was committed by this re-check.

### F1 — CLOSED

`captures/charges.jsonl` is now tracked (`git ls-files` lists it) and present in the tip tree. I
extracted the committed captures with `git archive HEAD docs/r1/reports/e2_a03_result_20261203/captures
| tar -x` and ran `sha256sum -c CAPTURES_SHA256SUMS` in the extracted directory: exit **0**, all six
entries `OK` (`charge_accounting.json`, `charges.jsonl`, `manifest.json`, `SEAL_RECEIPT.json`,
`spec.json`, `summary.json`). The committed file is 422,746 B and hashes to
`b67d1c582ca3a2a2889c1dceefc3d36e7ccf0e6f889321f94633a28240f766c9`, equal to the remote file and
to the `charges.jsonl` entry in the remote receipt map. The packaging defect is gone.

### F2 — CLOSED

`RECORD.md` §2 now states the ledger composition: "`charges.jsonl` has 5,080 lines, which decomposes
exactly as 1,200 manager calls + 3,880 CPU executions = 2,620 audit runs + 1,200 candidate runs + 60
start runs." Re-derived from the committed `charges.jsonl`: 5,080 lines, operations
`audit_runs` 2,620, `manager_calls` 1,200, `candidate_runs` 1,200, `start_runs` 60; the CPU-execution
total is 2,620 + 1,200 + 60 = 3,880. `charge_accounting.json` still has `claimed == completed` for all
five classes and `outside_completed_roots` all zero; the 4,386/12,515 caps are not approached.

### F3 — CLOSED

`RECORD.md` §5 no longer contains the uncaptured `16:22Z` later-check sentence. It now names the
`16:20:44Z` signed-runner capture as the release record. The capture still hashes to
`dc906b2d938eaa19bb751c817a4ff693b0149ea054a9d38541cbb36ccefa2ae4` and still reports: empty
`our procs`, port `18095` `CLOSED`, `gpu0.lock` `FREE`, card 0 `0 MiB`, and the card 1 foreign process
`847292` at 13,598 MiB untouched. The wording is now exactly what the capture supports.

### Regression checks at the new tip

- Authority hashes are unchanged and still match `origin/main`: note `11124e32…b43ec7`, spec
  `4faa25a3…a4a088`, binding review `d811a67b…f36ea9e`, preflight `683f2d9e…ee6cb13d`.
- Remote `SEAL_RECEIPT.json` is still `a791b84bbd3c4ca64e6be25ab603fc0a8a42ea7d073c5b5e8e8561578bb7c670`;
  I re-ran all **749** receipt entries on `deepthought2`: 0 missing, 0 mismatched.
- The six selected captures still hash to the values in the record: summary `f5f0bf86…f0919045`,
  manifest `c65bb4d9…0fc09265`, charges `b67d1c58…40f766c9`, accounting `c69f4c09…dd122a`,
  spec `4faa25a3…a4a088`, receipt `a791b84b…8bb7c670`.
- The frozen summary still matches the record field for field: `coverage_complete true`,
  `disposition relevance pass`, 60 roots, `root_coverage [60,60]`, `zero_eligible_roots 0`,
  `exclusions {}`, `missing_forecasts 0`, all roots `candidate_run_cap`, band shares
  60.17/74.08/89.67 %, stakes median `0.5475613556825564` with interval
  `[0.4633223102692251, 0.6107444199905097]`, `post_first_median_sigma_d 0.3369713026451403`,
  `frozen_c1_regret_sigma_d 0.137205`.
- No `STOP.json`, no rerun or new-submission claim, no sealed/test partition read. The record still
  scopes the result to the 60-root pilot and explicitly excludes a D.3 or gate reading.

The previous `VERDICT: NOT ACCEPTED` is superseded: all three findings are closed and no new finding
arose at this tip.

VERDICT: ACCEPTED
