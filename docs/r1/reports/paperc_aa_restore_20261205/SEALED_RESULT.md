# Paper C digits E2 A/A restore — completed attempt and verified seal

**Status: COMPLETE — declared fidelity verdict `PASS`.** The signed runner exited `rc=0`, sealed itself,
and the final seal verifies against the roster selection. This record reports the frozen result; it does
not decide a Paper C comparison, and it is not a sealed-partition read.

Task: `compute/20261205-02` under `R1-PAPERC-AA-RESTORE-LAUNCH` (Paper B first). Attempt
`20261204T0000Z-aa01`.

The launch evidence remains in
[`LAUNCH_RECORD.md`](LAUNCH_RECORD.md) at launch tip `5417ef2b`. This result record adds the completed
run, the sealed verdict, the charge reconciliation and byte copies of the frozen metadata.

## 1. Authority and binding

| Item | Value |
|---|---|
| Signed note | `docs/r1/authorizations/paperc_digits_e2_aa_restore_20261204.md` sha256 `73cb4434afe0ec9669ce9295e2337d9238526f9251afeada4e876ed14370b4f2` |
| Spec (outside the checkout) | `docs/r1/proposals/PAPERC_DIGITS_E2_AA_SPEC_DRAFT_20261204.json` sha256 `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |
| Executable checkout | `075af61f0e2732e4773144df5d065dcfc0a4177f` |
| Harness | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` |
| Published `main` at launch | `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7` |
| Attempt | `20261204T0000Z-aa01` |
| Seed manifest | `1a1ba7d4002fbbd78a1c34b5a099c1b620e1167b61350e219a2a7278a883ba69` |
| D26 vector | `0be88c7e86075fba47efba84edc1f6a6e9f4de4d50970e65d5f9d9db77759026` |
| Output root | `/ceph/dwong/paperc_digits_e2_aa/20261204T0000Z-aa01` |
| Sealed root | `/ceph/srv/dwong/paperb/paperc_digits_e2_aa/20261204T0000Z-aa01` |

The launch record's bound-input checks were repeated by the driver before dispatch
(`CHECKOUT_OK … spec=b6985e0d…`, `HARNESS_OK`) and the live published head matched the signed main. The
driver script hash was re-captured after the run as `captures/final/driver_sha256.txt`:
`01d441ba6a389b2e641f307fec21ccdea66ad5d8f951ac733845587556b9c94b`, matching the launch record. The
launch record's pre-launch root-absence and runner-pid lines are contemporaneous launch observations;
they are not post-hoc captures.

## 2. Execution

| Item | Value |
|---|---|
| Driver start | `2026-12-05T17:59:38Z` (`AA_RESTORE_START`, job `aa-restore-20261204T0000Z-aa01-c`) |
| Inert preflight | `PREFLIGHT_OK dispatch=false`; readiness read `2026-12-05T18:01:49Z` |
| First reference root | `2026-12-05T18:02:52Z` (`s54060`, `trial-001`) |
| Last continuation | `2026-12-05T18:59Z` (`stage_summary.json` written) |
| Final seal | `2026-12-05T19:03Z` (`SEAL_RECEIPT.json` written) |
| Driver end | `2026-12-05T19:03:58Z` `AA_RESTORE_DONE rc=0`; `19:04:02Z` `AA_RESTORE_EXIT rc=0` |
| Elapsed | 1 h 04 m 24 s |
| Reference roots | 12 / 12 complete (`s54060`–`s54071`) |
| Continuations | 12 / 12 complete, one per root |
| STOP / DEFER / FIDELITY_STOP | none; no such file exists in the output, scratch or sealed root |

`stage_summary.json` records `references_complete` = all twelve root keys, `continuations_complete` =
the twelve `(root, trial)` pairs, and `"verdict": "PASS"`. `PARITY_SUMMARY.json` reproduces the twelve
per-root parity verdicts; every one is `PASS` with terminal reason `candidate_run_cap` and the trial
recorded in the selection.

The completion and exit markers are in the final driver log, captured as
`captures/final/driver.log`: `AA_RESTORE_START 2026-12-05T17:59:38Z`, `PREFLIGHT_OK dispatch=false`,
`PASS`, `AA_RESTORE_DONE 2026-12-05T19:03:58Z rc=0` and `AA_RESTORE_EXIT 2026-12-05T19:04:02Z
rc=0`. Worker timestamps in that log are host-local (CET): the first reference root's `19:02:52`
local line is `2026-12-05T18:02:52Z`.

## 3. Charges against the signed ceilings

| Phase | Manager calls | CPU executions | Start runs | Candidate runs |
| --- | ---: | ---: | ---: | ---: |
| 12 references, including measured starts | 240 | 252 | 12 | 240 |
| Continuations, inherited remaining budgets | 110 | 110 | 0 | 110 |
| Aggregate | **350** | **362** | 12 | 350 |
| Signed ceiling | 1,920 | 492 | — | — |

Headroom: 1,570 manager calls and 130 CPU executions. The reference phase sits exactly at its own
252-CPU-execution ceiling (12 measured starts + 240 candidate runs); it did not exceed it. The charge
ledgers contain 492 reference lines (12 `start_runs` + 240 `manager_calls` + 240 `candidate_runs`) and
220 continuation lines (110 `manager_calls` + 110 `candidate_runs`). Each line is one charge event;
the `charge` field is a running budget index, not a unit count. In the reference phase the
start/candidate run counter runs 1–252 across roots and the manager-call counter runs 1–240 across
roots; in the continuation phase both counters run 1–110 across roots. The ledger schema has only
`charge`, `operation` and `root`, so it carries no uncertain-charge marker; no line is marked uncertain.

`stage_summary.continuations_complete` lists all twelve roots; `root_charges.continuation` lists eleven
nonzero entries. The missing entry is `s54070` (selected trial 20, the per-root run cap): its replay
starts on the already-debited state and adds zero manager calls and zero candidate executions, so it has
no charge line. The aggregate 110/110 continuation charges are unaffected, and `s54070`'s parity record
is `PASS` at trial 20 with terminal reason `candidate_run_cap`.

## 4. Roster selection and fidelity

`selection.json` records the twelve selected `(root, trial)` points before replay:

`54060:6, 54061:15, 54062:7, 54063:15, 54064:13, 54065:5, 54066:17, 54067:5, 54068:10, 54069:11,
54070:20, 54071:6`.

Its `reference_seal_sha256` is `91366dc7724c48881c90d07901da74a16f43ee7900a597a1f80a665a96e3d84d`,
which equals the sha256 of `sealed_reference/SEAL_RECEIPT.json` byte for byte. The twelve selected
trials equal the twelve `trial` fields in the continuation parity records. No root is missing and no
extra root entered.

## 5. Seal verification

The runner wrote `SEAL_RECEIPT.json` over the sealed tree; it hashes **3,266** files. The pre-replay
roster seal `sealed_reference/SEAL_RECEIPT.json` hashes **1,593** files. Selected digests:

| Object | sha256 |
|---|---|
| `SEAL_RECEIPT.json` (final seal) | `a39abd4448267735ffa1afbaea3c78ab76da516ca705ec93cbf140698b827081` |
| `sealed_reference/SEAL_RECEIPT.json` (roster seal) | `91366dc7724c48881c90d07901da74a16f43ee7900a597a1f80a665a96e3d84d` |
| `stage_summary.json` | `532337db3a151d956e7f84ff7d61743bb1cc855661c0e166eeb351cfc26d0f4d` |
| `selection.json` | `4146c88062ba0cb839dfa624085a80aeaa43cf05a46b5f69c95faa6ee29ff560` |
| `spec.json` | `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` (equals the signed spec) |
| `admission.json` | `1ca30906cf8b35a98077a9b87e04e9c6d113f0b8ba8d72408a9166c629788a0f` |
| `reference/charges.jsonl` | `104537a67188e851a846f2dee1e9395fef5ceba4dd506e32e4e697bf08b90efa` |
| `continuation/charges.jsonl` | `b7610bceba085d4f380912ae6491b3e2f28c6752b1a9a8035b62f09f46c8b67c` |

The receipt's `spec.json` entry, the captured `spec.json`, and the signed note's spec digest are the
same bytes. `captures/final/output_root_metadata.sha256` records the output-root hashes of
`stage_summary.json`, `selection.json`, `spec.json` and `admission.json`; each equals the sealed copy
listed above.

## 6. Cleanup and resource release

`captures/final/` holds the runner's post-run capture: `run_signed.rc` = `0`; port `18095`
`PORT_CLOSED`; card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa` returns 0 MiB. The foreign process
`847292` on card 1 (`13,598 MiB`) was untouched. All three canonical attempt roots are `PRESENT` (the
note preserves them); none was resumed. A separate read-only check at `2026-12-05T19:27:33Z`, captured
as `captures/final/post_run_processes.txt`, found no `llama-server`, `e2_route_watch.py` or `e2_aa_run`
process under `dwong` and the `gpu0.lock` not held; it is a post-run check, not an exit-time capture.

## 7. Captures

`captures/` holds byte copies: the launch-time captures (already covered by `SHA256SUMS.launch`,
25/25), the sealed metadata under `captures/sealed/` (including the two seal receipts, both charge
ledgers, the twelve parity files and the eligibility records), the post-run captures under
`captures/final/`, and `PARITY_SUMMARY.json`. `CAPTURES_SHA256SUMS` covers **57/57** files in the
captures tree and verifies from `captures/` with `sha256sum -c CAPTURES_SHA256SUMS`.

## 8. What happens next

- This record and its launch record go to an independent review at the final branch tip, then to the
  coordinator. The coordinator owns any merge to `main` and relays the result.
- The verdict feeds the Paper C A/A reference compilation together with the signed inputs. No further
  `20261204T0000Z-aa01` attempt is needed or permitted; a new attempt would require a new author
  decision.
- No remote submission was made for this record. The tmux sessions `…-aa01` and `…-aa01-b` are dead
  pre-run infrastructure failures and were not reused; only `…-aa01-c` produced the attempt root.

## 9. Decided alone

Waited for the driver to exit rather than interrupting it; verified the seal, the roster selection, the
parity records and the cleanup capture; copied metadata-only captures; did not rerun, resume or extend
the attempt; did not read or print any campaign metric, edited configuration or label value. The launch
record and its review stand unchanged.
