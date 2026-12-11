# Compute 20261211-229 — A4 unsigned, D.3c unauthorized; queue audited, no job

**for: coordinator**

**Task IDs.** `compute/20261210-01` — A4 predict-only Ada step: no runnable
step; the only blocker is the signed `R1-A4-PREDICT-ONLY` note and its PLAN row.
`compute/20261210-02` — D.3c engineering smoke: C5/C6/C8 delivered and
accepted, but the smoke is not authorized and its integration bundle is not on
`main`. Inherited recurring `cluster/20261126-03` pool watch: reported below.
This is a read-only queue audit and round close, not a scientific result.

**Cutoff.** Final fetch at `2026-12-11T20:04Z`; live host reads
`20:00:25Z`–`20:01:31Z`; A4/D.3c state re-read `20:02Z`.

**Base.** `origin/main`
`dfe9668299392abab03a6e05b081f450bf3e6dce` ("Merge the reviewed A4
authority/execution-root fix (265d1616) and its review-only binding
(0ea2bc48)", 16:24:30 +0100); coordinator queue
`f0ca902a2db76f0ba6a0998bdf6f0417c3241bcd` ("coord: D.3c bundle review + suite",
20:55:40 +0100); report parent `origin/coord/compute`
`13cd74c3457f96d7b5706cc3be4b048b5479199f` (report 228, 20:28:17 +0100).

**Deliverable branch.** `compute-20261211-round229`, based on
`origin/coord/compute` @ `13cd74c34`. Its tip is the commit that adds this
report, the captures and `reports/SHA256SUMS-229`; the delivery line states the
full tip. `coord/compute` is advanced by fast-forward; no history is rewritten.

## Result (six lines)

- **No Compute card is runnable at this queue.** A4 still waits only on the
  author's signature; D.3c waits on the coordinator's integration merge, the two
  author policy choices, the signed engineering-scope authorization and a launch
  card. No job was submitted this round and no Compute job ID exists.
- **The A4 launch package is ready and internally consistent; the signature is
  still absent.** The refreshed draft
  `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648`
  (`origin/writer-20261211-02-a4-run-authorization` @ `be937a725`) has
  `approved: false`. Its execution code `265d1616` and review `0ea2bc48` are
  both ancestors of `origin/main`; its inputs manifest `5977d2ce` and
  measurement receipt `99afd702` re-hash exactly on Ada. The signed note path is
  absent from every origin ref and `main`'s PLAN has **zero**
  `R1-A4-PREDICT-ONLY` rows.
- **The observable A4 launch condition is good.** Ada cards 0, 3, 5, 6 and 7
  are empty (48,427 MiB free); card 1, the measurement-bound
  `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`, had 39,265 MiB free, above the
  signed 34,816 MiB admission floor. The A4 run root
  `/data1/zli538/a4-predict-20261211a` is absent and no A4 process is live.
- **D.3c engineering is complete on branches; the smoke is not.** The
  coordinator's bundle `origin/coord-20261211-d3c-units` @ `318fb9a74` is 41
  files / +8,908 −10 over `main` and is **not** merged. The pinned
  pre-declaration file `fb663aa9` is `approved: false` / `frozen: false` and
  still has the two author-policy slots and `launch_paper_commit: <pending>`.
  The engineering-scope authorization is still the draft
  `b330e078` (`approved: false`) with `<pin>` code/harness/review/launch fields
  and `<author decision>` policy fields. No D.3c smoke, preflight, lease or
  model call has run.
- **The HTCondor pool still advertises no GPU device name.** At `20:00:25Z` it
  had **700 slots** (650 Dynamic, 43 Partitionable by `SlotType`);
  `CUDADeviceName` is undefined on all 693 slot ads that return it.
  `condor_q -submitter dwong` is empty; `condor_q -allusers` shows only another
  user's job `760341.0` (`friemer`, running).
- **No Paper B job, tmux session or held lease is live on any host, and nothing
  was submitted this round.** TASL-2 and TASL-7 have no tmux server, no GPU
  compute process and all five lease files free; Ada has no Paper B process and
  no A4/D.3c run root; deepthought's `dwong` queue is empty. The only remote
  commands were read-only `ssh` checks, and no Compute journal event was
  written.

## Card state

| Card | Deliverable state | What it waits on | Owner of the next step |
|---|---|---|---|
| `compute/20261210-01` — A4 predict-only Ada step | final draft `c8e65edc`, writer `be937a72`; code `265d1616`, review `0ea2bc48`, manifest `5977d2ce`, measurement `99afd702` all verified; no prediction run | signed `R1-A4-PREDICT-ONLY` note + PLAN row | Author (signature); then Compute runs R2-M2 train/dev dry-run and zero-shot A4 |
| `compute/20261210-02` — D.3c engineering smoke | C5/C6/C8 `717f5450`, review `a79fabfd` accepted with minors; all Local units and the pinned pre-declaration delivered and accepted; bundle `318fb9a7` not on `main` | bundle merge (coordinator); two policies (author); signed engineering-scope authorization (author); launch card (coordinator) | Coordinator, Author, then Compute |
| `cluster/20261126-03` — pool watch | HTCondor read above; no `dwong` job | recurring | Compute next round |

## A4 launch-package check

| Item | Value |
|---|---|
| Draft path | `docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md` @ `origin/writer-20261211-02-a4-run-authorization` `be937a725` |
| Draft SHA-256 | `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648` (matches `AUTHOR.md`) |
| State | `approved: false`; `signed_utc: <pending>`; `signed_by: <pending>` |
| Execution code | `265d16162c1e1738d5677dcf0b1894fb7d18cb64`, ancestor of `origin/main` |
| Code review | `0ea2bc48317156956ac015093f90efaac908065d`, ancestor of `origin/main` |
| Inputs manifest | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6`, verified at `/data1/zli538/a4_build_inputs_20261211l/inputs-20261211l/inputs_manifest.json` |
| Measurement receipt | `99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85`, verified at `/data1/zli538/a4_preflight_20261211i/measurement-20261211i.json` |
| Signed note | absent from `main` and every origin ref |
| PLAN row | zero `R1-A4-PREDICT-ONLY` rows on `main` |
| Run root | `/data1/zli538/a4-predict-20261211a` absent |
| Card condition | empty RTX 6000 Ada first; else free memory ≥ 34,816 MiB |

The manifest/measurement checks are hash-only; no label or evaluation value was
read. The existing `a4_preflight_20261211c…i`,
`a4_build_inputs_20261211j…l` and `a4_valuesfree_20261211{,b}` roots are
finished read-only artifacts, not live jobs.

## D.3c prerequisite check (refreshed after C5/C6/C8)

| Prerequisite | State | Remaining owner |
|---|---|---|
| C1 controller hook | harness branch `local-20261211-d3c-c1` @ `c9d26a8d` (harness repo, not this repo; Local report `de94922a`); worker-accepted | done |
| C4 featurizer | `6210b29a`, review `bb349135` accepted | done |
| Fixed smoke fixture | `b8081b6a`, review `2fc387b0` accepted | done |
| A5 sidecar digests | `d514a625`, review `40d8b612` final | done |
| Seed-namespace check | `7cfb99b4`, review `e0d52f10` final | done |
| C7 outcome/analysis | `21405d93`, review `2caad032` | done |
| C5 runner / C6 Y audit / C8 sidecar | `717f5450`, review `a79fabfd` accepted with minors | done |
| Pinned pre-declaration | branch `6424341a`, file `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261211.md` SHA-256 `fb663aa9`; review `4950c36e` accepted; `approved: false`; `baseline_policy` and `verify_seed_policy` are `<author decision>`; `launch_paper_commit: <pending>` | Author (two policies); Coordinator (merge + launch commit) |
| Integration bundle | `origin/coord-20261211-d3c-units` @ `318fb9a74`, 41 files, +8,908 −10 over `main`, not merged; coordinator records full-suite and Claude review before `main` | Coordinator |
| Engineering-scope authorization | draft `b330e078` on `origin/writer-20261211-03-d3c-smoke-authorization` @ `b060b0c0`; `approved: false`; `paper_commit`, `harness_commit`, `launch_spec_sha256`, `independent_review_commit`, `launch_id_and_fresh_attempt_root` all `<pin>`; both policies `<author decision>` | Writer (final pins); Coordinator (review/publication); Author (signature) |
| Signed authorization / launch card | none on any origin ref | Coordinator after signature |

The pinned pre-declaration names `paper_code_candidate: 717f5450` and
`paper_code_tree: 276e6d92e833852700bdc4dca0022bc924943e15`, `harness_commit:
0af0a49c`, `analysis_sha256: da298be1…`, and `seed_namespace_record_sha256:
ca8bdb13…`. It remains a review candidate, not a signed pre-declaration. If the
author chooses `per_call`, Local's small harness per-step seed unit is still
needed before the note can bind the harness commit; `fixed_pair` needs no new
code but is a deviation from the draft.

## Host reads

| Host | Read at (UTC) | Result |
|---|---|---|
| deepthought | `20:00:25` | `condor_q -submitter dwong` empty; `-allusers` 1 running (`friemer` `760341.0`); 700 slots; no `CUDADeviceName`; Titan X cards idle but no pool GPU advertised |
| TASL-2 | `20:01:31` | no tmux server; no GPU compute apps; `cpus-0-3`, `cpus-4-7`, `cpus-12-15`, `cpus-16-31`, `gpu0` lease files all free; no Paper B process |
| TASL-7 | `20:00:29` | no tmux server; no GPU compute apps; the same five lease files all free; no Paper B process |
| Ada | `20:01:03` | `ucrtasl`, `zli538`; tmux `hfup`, `perm`, `perm2` (other work, untouched); GPUs 0/3/5/6/7 empty (48,427 MiB), 1 free 39,265 MiB, 2 free 39,932 MiB, 4 free 39,313 MiB; no Paper B process; no `a4-predict*` or `*d3c*` root |

One operational note: the MagicDNS aliases used by report 228
(`portal_zhixu`, `experiment_zhixu`) no longer resolve from this session. The
direct-IP aliases in `~/.ssh/config` — `tasl2` (100.120.160.70), `tasl7`
(100.106.74.51), `ada_server` (100.79.185.61) — all worked. This did not block
any read and no host was unreachable through its configured alias.

## What this round did

1. Fetched `origin` and re-read `canon/README.md`, `canon/PAPER_B_PLAN.md`,
   `canon/COMPUTE.md`, `canon/agents/compute/SOUL.md`, PLAN §10 (through the
   11 Dec rows) and the next-phase runbook
   (`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`, §1–§2) from
   published `main`; read the live coordinator `STATE.md` order, the Compute
   cards `20261210-01` / `20261210-02`, `AUTHOR.md` and reports 225–228.
2. Re-read inherited `tasks/compute/20261126-00-takeover.md` and
   `compute/20261126-04`: both conditions they guard remain finished on `main`
   (kit c1 disposition and review merged in `166db0eb`; expansion G.1b is
   460/460 determinism PASS with its note published). Neither the kit c1 launch
   path nor G.1b was restarted, and no duplicate remote work was created.
3. Verified the final A4 draft hash, its two code pins against `main`, and its
   manifest and measurement receipts against the Ada host files. No model call,
   label read or launch-guard bypass.
4. Refreshed the D.3c prerequisite list after the accepted C5/C6/C8 units,
   checked the pre-declaration and authorization draft slots, and confirmed the
   integration bundle is not yet on `main`.
5. Read the live scheduler, sessions, leases and work roots read-only on
   deepthought, TASL-2, TASL-7 and Ada (captures below). No submission, no
   lease, no model call, no label read.
6. Wrote this report and its checksums on a separate task branch and
   fast-forwarded `coord/compute`. No code, evidence, pin or host state was
   changed.

## Decisions made alone

No job was submitted and no host was selected, so there is no placement
decision this round. I used the `tasl2` / `ada_server` direct-IP SSH aliases
after the MagicDNS names in report 228 failed to resolve; this changed no host
or evidence binding. The read-only checks are within the Compute SOUL's allowed
diagnostics; no assertion was relaxed and no waiting step was bypassed.

**Tests.** None run: no code changed, and the round consists of hash and host
reads only. The last code delivery (report 227) recorded focused 51 passed and
the nine-file D.3c suite 156 passed / 2 pre-existing failures.

**Review verdict.** Not applicable to this read-only report; it changes no code,
pin, evidence or host state, so no independent review is required. The last code
review that bears on the idle state is C5/C6/C8, ACCEPTED WITH MINORS
(`a79fabfd`).

## What happens next

- **A4:** on the author's signature of the run authorization and its PLAN row,
  publish the signed note and PLAN row; Compute then runs the R2-M2 train/dev
  dry-run and the zero-shot A4 prediction on the 6,658 IDs on one RTX 6000 Ada
  (empty card preferred; otherwise free memory ≥ 34,816 MiB), at most two
  attempts, reporting threshold 8 device-h, fallback STOP above 1 %.
- **D.3c:** the coordinator merges the integration bundle; the author gives the
  two policies (`counted_in_w` and `per_call` recommended). If `per_call` is
  chosen, Local delivers the harness per-step seed unit; Writer then binds the
  code/harness/review/launch pins, the note is independently reviewed and
  signed, and Compute runs the host/artifact checks, smoke preflight and the
  eight-campaign Fashion-MNIST engineering smoke. The Q6(a) sidecar placement is
  tested there. No production declaration follows from the smoke.
- **After those:** Gemma attempt 3 is queued after HPO-REF preparation (done)
  and the D.3c smoke, per runbook §2. The pool watch repeats next round.
- **Idle / blocked now:** no Compute job, no job ID, no held lease. A4 is
  blocked only on the author's signature; D.3c is blocked on the coordinator
  bundle merge, the two author policies and the signed authorization. Next
  round should check `AUTHOR.md` for `R1-A4-PREDICT-ONLY` and the D.3c policy
  reply, and `main` for the D.3c bundle merge.

## Captures

`queue-state.txt`, `deepthought.txt`, `deepthought-gpu.txt`, `tasl2.txt`,
`tasl7.txt`, `ada.txt`, `a4-state.txt`, `d3c-state.txt`, `journal-tail.txt`,
`ssh-alias.txt`. Checksums are in `reports/SHA256SUMS-229`.
