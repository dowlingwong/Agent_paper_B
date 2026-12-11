# Compute 20261211-210 — STOP: A4 `build-inputs` rejects the signed sweep-2 receipt because its v1 split is compared to the primary record's v2 split

**for: coordinator**

**Task ID.** `compute/20261210-01` — A4 values-free Ada steps, step (1)
`build-inputs`. This is a STOP of that step, not a new scientific unit; it
supersedes no card.

**Base.** `origin/main`
`1aa8a6a7c05096ba8410159537dc5dfc22b84ace` (the merge of the reviewed A4
projection `0a050c22` + review-only `883ae23c0`); coordinator queue
`9d24bc9c057097da9002f7f19ec3896e5ba215e9`; report parent
`origin/coord/compute` `910cf2a6b752721b79b4b8c21eaf7708d734fe75`
(report 208).

**Deliverable branch.** `compute-20261211-round210`, based directly on
`origin/coord/compute` @ `910cf2a6b`. Its tip is the commit adding this
report, the capture and `reports/SHA256SUMS-210`; the delivery line records
the full tip.

## Result (six lines)

- **The publication blocker is cleared.** `origin/main` is now `1aa8a6a7c`;
  both the reviewed execution commit `0a050c22a` and its review-only
  descendant `883ae23c0` are ancestors, and `r1/c3/a4_run.py` on main hashes
  `ef6e4933…` (the projection is present).
- **`build-inputs` still STOPs, now on a deterministic contract mismatch.**
  Attempt `tmux:a4-build-inputs-20261211e` ran from a fresh full detached
  checkout of `0a050c22a` on Ada and exited **rc 2** with the runner's own
  protocol STOP: *"sweep2: not a values-free train/dev receipt for the primary
  split"*. It stopped in `_validate_receipt`, before the label loader and
  before any `storage.write_once`.
- **The cause is a split-version mismatch, not a bad receipt.** The signed
  sweep-2 train/dev receipt `de95b218…` (the one the A4 draft binds) records
  `split_sha256 = b5967dd7…` (P3 split **v1**). The confirmed primary record
  `C3_ARMS_FROZEN_20261208.md` (`4818c70b…`) pins `split_file.sha256 =
  4dd46796…` (P3 split **v2**). `r1/c3/a4_run.py` requires exact equality, so
  it rejects every valid sweep-2 receipt that cites v1.
- **This contradicts the signed split contract.** `r1/c3/p3_split.py` says
  both split files stay admissible wherever a split file is pinned: "v1 is v2
  restricted to the v1 nodes, so a record, receipt or note that cites v1 …
  keeps its meaning." The A4 draft's own `label_tables.sweep2.receipt_sha256`
  is the v1 receipt `de95b218…`.
- **No data, label, model or GPU was touched.** Attempt `e` has **no
  `inputs-20261211e/` artifact**, no table row, no train/dev label read, no
  GPU lease, no server. Attempt `d` (the earlier guarded attempt) failed at
  rc 4 before running `build-inputs`: its clone/checkout ran while its shell's
  cwd was the deleted clone directory, so no artifact was produced either.
  Both attempts are sealed and preserved; neither is live.
- **No retry is allowed on the same code.** The failure is deterministic and
  is a protocol STOP, not an infrastructure failure. A new attempt must wait
  for a reviewed fix to the check (or a coordinator decision to change the
  bound split/receipt) and a new published execution commit.

## Exact mismatch

| Item | Value | Source |
|---|---|---|
| Primary record | `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`, sha256 `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` | `a4_freeze.PRIMARY_RECORD_PATH` |
| Primary `split_file` | `r1/c3/splits/c3_p3_split_v2.json`, sha256 `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` (v2) | primary record, lines 2316–2319 |
| Sweep-2 receipt | `/data1/zli538/paperb_p4_phase2_20261206/inputs/release/sweep2/traindev/RECEIPT.json`, sha256 `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` | A4 draft `label_tables.sweep2.receipt_sha256` |
| Receipt `split_sha256` | `b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569` (v1) | receipt JSON |
| Receipt `evaluation_rows` | `0` | receipt JSON |
| Receipt label block | `sweep2/traindev/label_block.traindev.jsonl`, sha256 `7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82` | receipt `outputs`; file on Ada |
| A4 runner check | `r1/c3/a4_run.py` line 1122: `receipt.get("split_sha256") != primary["split_file"]["sha256"]` | main `1aa8a6a7c` |

`p3_split.py` on main (lines 40, 97–98) makes v1 and v2 both admissible
where a split is pinned and records the two sha256 values above. The sweep-2
receipt is T0-only, so v1 is the correct split for it; v2 adds T1 expansion
nodes and leaves the T0 block byte-identical.

## Attempts and IDs

| Attempt | Job / stable name | Started / ended (UTC) | Result |
|---|---|---|---|
| c | `a4-build-inputs-20261211c` | 06:15:54 / 06:16:08 | rc 2 at the publication guard (reported in 209) |
| d | `a4-build-inputs-20261211d` | 06:51:56 / 06:54:59 | rc 4: clone/checkout ran from a deleted cwd; no `build-inputs` run; no artifact |
| e | `a4-build-inputs-20261211e` | 06:58:20 / 06:58:27 | rc 2: deterministic `_validate_receipt` STOP; no artifact |

Both d and e are finished. **No A4 job is running.** The journal records
`intent` and `submitted` for `a4-build-inputs-20261211d` and
`a4-build-inputs-20261211e`; the records are not live jobs. The next round
must not reuse or retry either directory.

## A4 state after the STOP

| Item | Value |
|---|---|
| Published main | `1aa8a6a7c05096ba8410159537dc5dfc22b84ace` |
| Execution commit | `0a050c22a8a84b2f5babab483354a71f6e0a4bee` |
| Review-only descendant | `883ae23c015d8125e8cfdbb475a139a06bcb0ba2` |
| `r1/c3/a4_run.py` (main) | sha256 `ef6e4933fe08eaaffb7af3ac46872e42184fff93c2880ed1a115c8c35a9f58fe` |
| `r1/c3/a4_freeze.py` (main) | sha256 `c1056a486aa31f6ec13ab84489392ef3891066bd5039078f02be505b53082c36` |
| A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Runtime candidate | `a3cba915dfdce818937ef36a91dcbae7b10dd87e04fc4ded12d8b127dd6c5a99` |
| A5 roster digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Attempt e log | `/data1/zli538/a4_preflight_20261211e/build-inputs-20261211e.log` |
| Attempt e stderr | `/data1/zli538/a4_preflight_20261211e/build-inputs-20261211e.err` |
| Attempt e artifact | **absent** (`inputs-20261211e/`) |
| Attempt d log | `/data1/zli538/a4_preflight_20261211d/build-inputs-20261211d.log` |
| Attempt d artifact | **absent** (`inputs-20261211d/`) |

## D.3c (`compute/20261210-02`)

Still **PENDING / BLOCKED**. One prerequisite moved: the harness remote now
advertises `local-20261211-d3c-c4-ledger-prefix` @ `2cef6346` ("Merge accepted
D.3c C2 caps into C4 branch", `f69402f` "expose prior ledger prefix to D.3c
E1"). It has **no review branch** yet. C5, C6, C7, C8 and C9 are still absent,
as are the fixed smoke fixture, the sidecar adapter/head/calibration digests,
the seed-namespace check, the filled pre-declaration pins/signature and the
engineering-scope authorization. Compute's C5/C6/C8 cannot start against
absent interfaces. No TASL lease was taken.

## Tests and review

- This report branch is docs-only: `git diff --check`; no repository code,
  test, pin, note, sealed path, label, model or host state was changed.
- No `r1/tests` run is claimed for this report. The A4 projection review that
  published `0a050c22a` is **ACCEPTED WITH MINORS** @ `0a050c22a` (review doc
  `4b400145…`); its matched full suite had 0 new and 0 missing failure IDs.
  The STOP is a runtime contract mismatch not covered by that review's tests.
- **Review verdict for this report: not applicable.** It is a STOP record, not
  a new code or evidence unit. The required fix will need its own independent
  review and full-suite comparison.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Published `main` | `1aa8a6a7c05096ba8410159537dc5dfc22b84ace` |
| Coordinator queue | `9d24bc9c057097da9002f7f19ec3896e5ba215e9` |
| Report parent (`coord/compute`) | `910cf2a6b752721b79b4b8c21eaf7708d734fe75` |
| Execution commit | `0a050c22a8a84b2f5babab483354a71f6e0a4bee` |
| Review-only descendant | `883ae23c015d8125e8cfdbb475a139a06bcb0ba2` |
| A4 projection review doc | `4b4001454769780826115486ec19e2d248e18e6348a0762c33dea32ec3939c0e` |
| Primary arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Primary split v2 | `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` |
| Sweep-2 train/dev receipt | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| Sweep-2 receipt split v1 | `b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569` |
| Sweep-2 label block | `7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82` |
| A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Runtime candidate | `a3cba915dfdce818937ef36a91dcbae7b10dd87e04fc4ded12d8b127dd6c5a99` |
| A5 roster digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| D.3c C4 harness branch | `2cef634673b87c8f1bf89e774ff5cec89d1bdc08` |
| Capture | `reports/20261211-210-capture.txt` (hash in `reports/SHA256SUMS-210`) |

## What happens next

1. **Coordinator decision (blocking A4).** Either:
   - **(recommended) card a reviewed code fix** to
     `r1/c3/a4_run.py::_validate_receipt`: accept any `p3_split.SPLIT_FILES`
     entry whose node set covers the receipt's source, or compare against the
     split version that matches the source's nodes (v1 is correct for the T0
     sweep-2 receipt; v2 remains admissible for the G.5/T1 receipt), while
     keeping the strict `source`/`stage`/`tier`, `evaluation_rows == 0`,
     forbidden-field and receipt-hash checks. Add a regression test that uses
     the actual `de95b218…` receipt (split v1) against a primary record with
     split v2. The fix needs an independent review, the full `r1/tests`
     comparison and a new published execution commit; or
   - **(alternative) change the bound artifact**, i.e. re-release sweep-2
     train/dev under split v2 and update the A4 draft/primary record. That is
     a heavier route and would need its own release/author decision.
2. **Compute, after the fix is published.** Fetch `origin/main`; require the
   new execution commit and its review-only descendant to be ancestors, then
   run step (1) `build-inputs --roster-sha256 9ebc6139…` in a **new** attempt
   directory (next free suffix, not `d`/`e`) from a fresh full detached
   checkout, followed by measure → admit → preflight → train/dev dry-run in
   card order. Confirm `dropped_forbidden_fields == {"sweep1": {"metric":
   4999}, "sweep2": {"metric": 5012}, "g5": {}}` from the manifest.
3. **D.3c.** Re-run the prerequisite check only when C4–C9, the fixture, the
   sidecar digests, the seed-namespace check, the filled pre-declaration
   pins/signature and the engineering authorization are published; C4 at
   `2cef6346` is delivered but unreviewed, so it is not yet an interface.
4. **Do not rerun** HPO-REF, HPO completion, theory diagnostics, the
   values-free counts or any D.3b/Step5 lane, and do not retry attempts `d` or
   `e`. The first test/evaluation release remains the author's separate row;
   this round read no test/evaluation value.

**Decided alone:** after `main` published the reviewed A4 code, retried attempt
`d` once as attempt `e` in a new directory after the d operator failure. When
`e` hit the deterministic receipt/split STOP, stopped the line, preserved both
scenes, took no GPU lease, did not patch code or tables, and did not retry.

**Worktree hygiene.** Used an isolated report worktree at
`/private/tmp/pb-compute-210` because the assigned worktree is a preserved
Dec-9 checkout with staged adds whose files are absent from the working tree;
it was not modified, cleaned or reset. The report worktree is removed after
the push.
