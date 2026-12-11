# Compute 20261211-230 — A4 unsigned; D.3c bundle merged but smoke unauthorized; no job

**for: coordinator**

**Task IDs.** `compute/20261210-01` — A4 predict-only Ada step: no runnable
step; the only blocker is the signed `R1-A4-PREDICT-ONLY` note and its PLAN row
(HPO-REF under the same card is complete and accepted). `compute/20261210-02` —
D.3c engineering smoke: C5/C6/C8 are delivered, accepted and now on `main`, but
the smoke is not authorized and its launch card does not exist.
`compute/20261211-01` — P1/P2 theory diagnostics: closed (record on `main`
`8df52bf74`; addendum `5fcc25d5f` accepted). Inherited recurring
`cluster/20261126-03` pool watch: reported below. This is a read-only queue
audit and round close, not a scientific result.

**Cutoff.** Final fetch at `2026-12-11T20:38Z`; live host reads
`20:36:02Z`–`20:37:00Z`; A4/D.3c state re-read `20:37:30Z`.

**Base.** `origin/main`
`d25185cd5bbba4eadeae1f74c93f59f9810f2487` ("Merge the reviewed D.3c
engineering units (C4, fixture, sidecar, seed namespaces, C7, C5/C6/C8, draft
pins; no run authority)", 21:24:15 +0100); coordinator queue
`d309709b45ab3cd8536c966293c9f7da77001832` ("coord: D.3c bundle on main",
21:24:18 +0100); report parent `origin/coord/compute`
`ed7df798b8e9174e4891670c66de4b42d3ed82f6` (report 229, 21:03:46 +0100).

**Deliverable branch.** `compute-20261211-round230`, based on
`origin/coord/compute` @ `ed7df798b`. The branch carries this report, the
captures and `reports/SHA256SUMS-230`; the delivery line states the full tip.
`coord/compute` is advanced by fast-forward; no history is rewritten.

## Result (six lines)

- **No Compute card is runnable at this queue.** A4 waits only on the author's
  signature; D.3c waits on Local's B1/B2 pre-smoke conditions, the two author
  policy choices, the Writer's final pins and the coordinator's publication and
  launch card. No job was submitted this round and no Compute job ID exists.
- **The A4 signature is still absent.** The path
  `docs/r1/authorizations/c3_a4_predict_only_20261211.md` has **zero commits
  reachable from any origin ref**, and `main`'s PLAN has **zero**
  `R1-A4-PREDICT-ONLY` rows. The reviewed draft
  `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648` is still
  `approved: false` on `origin/writer-20261211-02-a4-run-authorization`
  @ `be937a725`.
- **The observable A4 launch condition is good.** Ada cards 0, 3, 5 and 7 are
  empty (48,427 MiB free); card 1, the measurement-bound
  `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`, has **39,261 MiB free**, above
  the signed 34,816 MiB admission floor. The run root
  `/data1/zli538/a4-predict-20261211a` is absent and no A4 process is live.
- **The D.3c engineering bundle is now on `main`, but the smoke is still not
  authorized.** `main` `d25185cd5` carries C5/C6/C8 with the same bytes as the
  accepted tip `717f5450`. The pre-declaration is still `approved: false` /
  `frozen: false` with `launch_paper_commit: <pending>` and
  `paper_code_candidate: 717f5450` (it must be re-bound to the merged `main`
  commit); the engineering-scope authorization is still the draft
  `b330e078` with `<pin>` code/harness/launch fields and both policies
  `<author decision>`.
- **The HTCondor pool still advertises no GPU device name.** At `20:36:08Z` it
  had **558 slots** (1 Owner / 515 Claimed / 41 Unclaimed / 1 Backfill);
  `CUDADeviceName` is undefined on all 558. `condor_q -submitter dwong` is
  empty; `condor_q -allusers` shows only another user's job `760341.0`
  (`friemer`, running). Job `760065` is in history as `X` (removed), so it
  never matched.
- **No Paper B job, tmux session or held lease is live on any host, and nothing
  was submitted this round.** The journal's last event is the A4 build-inputs
  run at `15:27:33Z`; no `intent`/`submitted` event was written this round.
  No label, evaluation or test value was read.

## Card state

| Card | Deliverable state | What it waits on | Owner of the next step |
|---|---|---|---|
| `compute/20261210-01` — A4 predict-only Ada step | HPO-REF complete and accepted; A4 package ready: draft `c8e65edc`, code `265d1616`, review `0ea2bc48`, manifest `5977d2ce`, measurement `99afd702` all verified; no prediction run | signed `R1-A4-PREDICT-ONLY` note + PLAN row | Author (signature); then Compute runs R2-M2 train/dev dry-run and zero-shot A4 |
| `compute/20261210-02` — D.3c engineering smoke | C5/C6/C8 delivered `717f5450`, review `a79fabfd` accepted with minors; integration bundle merged to `main` `d25185cd5`; pre-declaration and authorization drafts still unsigned | Local B1 guard + B2 fixture fix; two policies (author); Writer final pins; coordinator publication + launch card | Local, Author, Writer, Coordinator; then Compute smoke preflight/run |
| `compute/20261211-01` — P1/P2 theory diagnostics | **closed**: record merged `8df52bf74`; docs-only addendum `5fcc25d5f` accepted (`de8be21a`) | — | none |
| `cluster/20261126-03` — pool watch | read below; no `dwong` job, no GPU device name | recurring | Compute next round |

## A4 launch-package check

| Item | Value |
|---|---|
| Draft path | `docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md` @ `origin/writer-20261211-02-a4-run-authorization` `be937a725` |
| Draft SHA-256 | `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648` |
| State | `approved: false`; `signed_utc: <pending>`; `signed_by: <pending>` |
| Execution code | `265d16162c1e1738d5677dcf0b1894fb7d18cb64`, ancestor of `origin/main` |
| Code review | `0ea2bc48317156956ac015093f90efaac908065d`, ancestor of `origin/main` |
| Inputs manifest | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6`, re-hashed on Ada this round |
| Measurement receipt | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85`, re-hashed on Ada this round |
| Signed note | absent from `main` and every origin ref |
| PLAN row | zero `R1-A4-PREDICT-ONLY` rows on `main` |
| Run root | `/data1/zli538/a4-predict-20261211a` absent |
| Card condition | empty RTX 6000 Ada first; else free memory ≥ 34,816 MiB |

The manifest/measurement checks are hash-only; no label or evaluation value was
read. The existing `a4_preflight_20261211c…i`,
`a4_build_inputs_20261211j…l` and `a4_valuesfree_20261211{,b}` roots are
finished read-only artifacts, not live jobs.

## D.3c prerequisite check (refreshed after the bundle merge)

| Prerequisite | State | Remaining owner |
|---|---|---|
| C1 controller hook | harness branch `local-20261211-d3c-c1` @ `c9d26a8d` (harness repo, not this repo); worker-accepted | done |
| C4 featurizer | `6210b29a`, review `bb349135` accepted | done |
| Fixed smoke fixture | `b8081b6a`, review `2fc387b0` accepted | done |
| A5 sidecar digests | `d514a625`, review `40d8b612` final | done |
| Seed-namespace check | `7cfb99b4`, review `e0d52f10` final | done |
| C7 outcome/analysis | `21405d93`, review `2caad032` | done |
| C5 runner / C6 Y audit / C8 sidecar | `717f5450`, review `a79fabfd` accepted with minors; file bytes unchanged on `main` | done |
| Integration bundle | **merged to `main` `d25185cd5`** (20 minutes after report 229's cutoff); review `529d7ff8` accepted with conditions | done |
| Pinned pre-declaration | `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261211.md` SHA-256 `fb663aa9`; `approved: false`, `frozen: false`; `launch_paper_commit: <pending>`; `paper_code_candidate: 717f5450` must be re-bound to the merged `main` commit; both policies `<author decision>` | Author (policies); Local/Coordinator (rebind + merge) |
| Local pre-smoke conditions | **B2** fixture tests fail on a fresh clone with the pinned harness `0af0a49c`; **B1** `featurize_ledger` guard for G.5 `diff_application` still to do | Local |
| Engineering-scope authorization | draft `b330e078` on `origin/writer-20261211-03-d3c-smoke-authorization` @ `b060b0c0d`; `approved: false`; `paper_commit`, `harness_commit`, `launch_spec_sha256`, `independent_review_commit`, launch root all `<pin>`; both policies `<author decision>` | Writer (pins); Coordinator (review/publication); Author (signature) |
| Signed authorization / launch card | none on any origin ref | Coordinator after signature |

The pinned pre-declaration names `paper_code_candidate: 717f5450`,
`paper_code_tree: 276e6d92e833852700bdc4dca0022bc924943e15`, `harness_commit:
0af0a49c`, `analysis_sha256: da298be1…`, and `seed_namespace_record_sha256:
ca8bdb13…`. It remains a review candidate, not a signed pre-declaration. If the
author chooses `per_call`, Local's small harness per-step seed unit is still
needed before the note can bind the harness commit; `fixed_pair` needs no new
code but is a deviation from the draft.

## Pool watch (cluster/20261126-03)

| Read | Value |
|---|---|
| Time | `20:36:08Z` |
| Slots | 558 total: 1 Owner, 515 Claimed, 41 Unclaimed, 1 Backfill |
| GPU device names | `CUDADeviceName` undefined on all 558 slots (no H200/H100/A100/L40S advertised) |
| Our queue | `condor_q -submitter dwong` empty |
| All users | one running job: `friemer` `760341.0` |
| T1 job `760065` | history status `X` (removed); never matched |
| NEMO2 machines | `g4401.nemo.privat`, `g4402.nemo.privat` present, but no GPU device name advertised |

No request was edited and no job was submitted.

## Host reads

| Host | Read at (UTC) | Result |
|---|---|---|
| deepthought | `20:36:08` | 40 CPUs; load 1.42 / 1.36 / 1.57; 421 GiB available; `condor_q -submitter dwong` empty; 1 other running job; 558 slots, no `CUDADeviceName` |
| TASL-2 | `20:37:00` | no tmux server; GPU 353 MiB used / 24,564 MiB total / 23,830 MiB free / 0 %; no GPU compute apps; no Paper B process; no lease holder |
| TASL-7 | `20:36:18` | no tmux server; GPU 48 MiB used / 24,564 MiB total / 24,025 MiB free / 0 %; no GPU compute apps; no Paper B process; no lease holder |
| Ada | `20:36:37` | `zli538`; tmux `hfup`, `perm`, `perm2` (other work, untouched); GPUs 0/3/5/7 empty (48,427 MiB free), 1 free 39,261 MiB (the A4-measured card, 100 % foreign util), 2 free 39,518 MiB, 4 free 39,313 MiB, 6 free 44,685 MiB (3,747 MiB foreign isaacsim); no Paper B process; no `a4-predict*` or `*d3c*` root; `/data1` 2,141 G free |

No host was selected for a job, because no job was runnable.

## Jobs and recorded IDs

**No job was submitted this round; no `intent`/`submitted` event was written.**
The journal (`$PAPERB_COMPUTE_STATE/round.json`) still ends at
`2026-12-11T15:27:33+00:00`, `compute/20261210-01`,
`a4-build-inputs-20261211l`, `submitted`; that root is a finished read-only
artifact, not a live job. No earlier Compute job ID is active on any host.

## Tests and review verdict

**Tests.** None run: no code, pin, evidence or host state was changed; the round
is a hash, queue and host audit. The last code delivery (report 227) recorded
the focused card command **51 passed**, the broader nine-file D.3c suite
**156 passed / 2 failed** with the same two pre-existing failures at base
(`105 passed / 2 failed`), and no new failure.

**Review verdict.** Not applicable to this read-only report. The reviews that
bear on the idle state are C5/C6/C8 **ACCEPTED WITH MINORS** (`a79fabfd`) and
the D.3c units bundle **ACCEPTED WITH CONDITIONS** (`529d7ff8`: B1/B2 are
pre-smoke conditions, not merge blockers).

## What this round did

1. Fetched `origin` and re-read `canon/README.md`, `canon/PAPER_B_PLAN.md`,
   `canon/COMPUTE.md`, `canon/agents/compute/SOUL.md`, PLAN §10 (through the
   11 Dec rows) and the next-phase runbook
   (`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`, §2 and §7).
2. Read the live coordinator `STATE.md`, `AUTHOR.md`, the Compute cards
   `20261210-01`, `20261210-02`, `20261211-01`, and the latest
   `coord/compute` reports (227–229).
3. Re-read inherited `tasks/compute/20261126-00-takeover.md` and
   `compute/20261126-04`: both conditions they guard are finished on `main`
   (kit c1 disposition and review merged in `166db0eb`; expansion G.1b is
   460/460 determinism PASS with its note published). Neither the kit c1 launch
   path nor G.1b was restarted, and no duplicate remote work was created.
4. Verified the A4 signature absence, the draft hash, the two code pins, and
   the manifest/measurement hashes on Ada. No model call, label read or
   launch-guard bypass.
5. Refreshed the D.3c prerequisite list after the bundle merge, re-hashed the
   C5/C6/C8 files on `main` against the accepted tip, and checked the
   pre-declaration and authorization slots.
6. Read the live scheduler, sessions, leases and work roots read-only on
   deepthought, TASL-2, TASL-7 and Ada (captures below). No submission, no
   lease, no model call, no label read.
7. Wrote this report and its checksums on a separate task branch and
   fast-forwarded `coord/compute`. No code, evidence, pin or host state was
   changed.

## Decisions made alone

No job was submitted and no host was selected, so there is no placement
decision this round. I used the `tasl2` / `tasl7` / `ada_server` direct-IP SSH
aliases after the MagicDNS names failed in report 228; this changed no host or
evidence binding. The read-only checks are within the Compute SOUL's allowed
diagnostics; no assertion was relaxed and no waiting step was bypassed.

## What happens next

- **A4:** on the author's signature of the run authorization and its PLAN row,
  publish the signed note and PLAN row; Compute then runs the R2-M2 train/dev
  dry-run and the zero-shot A4 prediction on the 6,658 IDs on one RTX 6000 Ada
  (empty card preferred; otherwise free memory ≥ 34,816 MiB), at most two
  attempts, reporting threshold 8 device-h, fallback STOP above 1 %.
- **D.3c:** Local closes B2 (fresh clone + pinned harness `0af0a49c`, reviewer
  rerun) and B1 (`featurize_ledger` refuses G.5 `diff_application`); the author
  gives the two policies (`counted_in_w` and `per_call` recommended). If
  `per_call` is chosen, Local delivers the harness per-step seed unit. The
  pre-declaration is re-bound to the merged `main` commit (`paper_code_candidate`
  / `launch_paper_commit`), Writer binds the note pins, the note is
  independently reviewed and signed, and the coordinator publishes it and
  issues the launch card. Compute then runs the host/artifact checks, smoke
  preflight and the eight-campaign Fashion-MNIST engineering smoke; the Q6(a)
  sidecar placement is tested there. No production declaration follows from
  the smoke.
- **After those:** Gemma attempt 3 is queued after HPO-REF preparation (done)
  and the D.3c smoke, per runbook §2. The pool watch repeats next round.
- **Idle / blocked now:** no Compute job, no job ID, no held lease. A4 is
  blocked only on the author's signature; D.3c is blocked on Local's B1/B2 fixes,
  the two author policies, Writer pins, and the coordinator's publication and
  launch card. Next round should check `AUTHOR.md` for `R1-A4-PREDICT-ONLY` and
  the D.3c policy reply, `main` for any re-bound D.3c pre-declaration, and
  `coord/coordinator` for a D.3c launch card.

## Captures

`queue-state.txt`, `a4-state.txt`, `d3c-state.txt`, `deepthought.txt`, `tasl2.txt`,
`tasl7.txt`, `ada.txt`, `journal-tail.txt`, `ssh-alias.txt`. Checksums are in
`reports/SHA256SUMS-230`.
