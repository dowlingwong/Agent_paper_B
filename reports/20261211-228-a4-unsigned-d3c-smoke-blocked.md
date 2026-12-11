# Compute 20261211-228 — A4 unsigned; D.3c units accepted, smoke authorization unsigned; no job

**for: coordinator**

**Task IDs.** `compute/20261210-02` — D.3c code-diff sidecar engineering
smoke: units **C5/C6/C8** are delivered and independently accepted (report
227); the smoke itself is still blocked at its named prerequisites.
`compute/20261210-01` — A4 predict-only values-free/Ada step: blocked only on
the signed `R1-A4-PREDICT-ONLY` note and its PLAN row. Inherited recurring
`cluster/20261126-03` pool watch. This is a read-only queue audit and round
close, not a scientific result.

**Cutoff.** Final fetch and live reads at `2026-12-11T19:28Z` (deepthought
`19:27:19Z`; TASL-2 `19:28:10Z`; TASL-7 `19:27:28Z`; Ada `19:27:47Z`).

**Base.** `origin/main`
`dfe9668299392abab03a6e05b081f450bf3e6dce` ("Merge the reviewed A4
authority/execution-root fix (265d1616) and its review-only binding
(0ea2bc48)", 16:24:30 +0100); coordinator queue
`49c5c4c60c8e3f237508c91dbdaef8856754e0d5` ("coord: D.3c smoke authorization
+ pins carded", 19:55:05 +0100); report parent `origin/coord/compute`
`e501a89c616f87683aa540466950edb470985921` (report 227, 19:53:47 +0100).

**Deliverable branch.** `compute-20261211-round228`, based on
`origin/coord/compute` @ `e501a89c6`. Its tip is the commit that adds this
report, the captures and `reports/SHA256SUMS-228`; the delivery line states the
full tip. `coord/compute` is advanced by fast-forward; no history is rewritten.

## Result (six lines)

- **No Compute card is runnable at this queue.** A4 waits on the author's
  signature; D.3c engineering is delivered but the smoke waits on the
  engineering-scope authorization and two author policy choices. The recurring
  pool watch is reported below.
- **The A4 signature is still absent.** The path
  `docs/r1/authorizations/c3_a4_predict_only_20261211.md` has **zero commits
  reachable from any origin ref**, and main's PLAN contains **zero**
  `R1-A4-PREDICT-ONLY` rows. The refreshed draft
  `c8e65edcbe8918641c1e8db25d1f72b3486247e96623943748bc405087b20648` is on
  `origin/writer-20261211-02-a4-run-authorization` @ `be937a725` (recheck
  `939b2f80`). `AUTHOR.md` still marks the author's reply "NOT yet given".
- **The observable A4 launch condition is good.** Ada GPU 1
  (`GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`, the card bound by measurement
  `99afd702`) had **39,287 MiB free** at `19:27:47Z`, above the signed
  **34,816 MiB** admission floor; it is at 100 % foreign utilisation, which
  R1-CARD-SHARE permits while the memory floor holds. Ada cards 0, 3, 6 and 7
  are empty (48,427 MiB free), so the empty-card preference is available. The
  run root `/data1/zli538/a4-predict-20261211a` is absent and no A4 process is
  live.
- **D.3c engineering is now complete on branches; the smoke is not.**
  Compute's C5/C6/C8 tip `717f54500` (review `a79fabfdd`, ACCEPTED WITH
  MINORS) carries the 26 unmerged interface commits from Local. The Local
  units exist on their branches (C4 `6210b29a`, fixture `b8081b6a`, sidecar
  `d514a625`, seed namespaces `7cfb99b4`, C7 `21405d93`, pinned pre-declaration
  `6424341a`). The engineering-scope authorization is only the draft
  `b060b0c0d` on `origin/writer-20261211-03-d3c-smoke-authorization`:
  `approved: false`, `paper_commit: <pin>`, `harness_commit: <pin>`,
  `baseline_policy: <author decision>`, `verify_seed_policy: <author
  decision>`. No smoke, smoke preflight, lease or model call was run.
- **The HTCondor pool still advertises no GPU device name.** At `19:27:19Z`
  it had **547 slots** (1 Owner / 505 Claimed / 40 Unclaimed / 1 Drain) and
  `CUDADeviceName` undefined on all 547. `condor_q -submitter dwong` is empty;
  `condor_q -allusers` shows only another user's job `760341` (`friemer`,
  running).
- **No Paper B job, tmux session or held lease is live on any host, and
  nothing was submitted this round.** TASL-2 and TASL-7 have no tmux server,
  no GPU compute process and all five lease files free; Ada has no Paper B
  process and no A4/D.3c root; deepthought's `dwong` queue is empty. The only
  remote commands were read-only `ssh` checks, and no Compute journal event
  was written.

## Card state

| Card | Deliverable state | What it waits on | Owner of the next step |
|---|---|---|---|
| `compute/20261210-01` — A4 predict-only Ada step | inputs manifest `5977d2ce` (6,658 IDs, values-free); measure/admit/preflight PASS at code `265d1616`; no prediction run | signed `R1-A4-PREDICT-ONLY` note + PLAN row | Author (signature); then Compute runs R2-M2 train/dev dry-run and the zero-shot A4 prediction |
| `compute/20261210-02` — D.3c engineering smoke | C5/C6/C8 delivered `717f54500`, review `a79fabfdd` accepted with minors; C1/C4/C7/fixture/sidecar/seed units on Local branches; pinned pre-declaration `6424341a` | engineering-scope authorization on `main` (draft `b060b0c0d` has `<pin>` fields) + `baseline_policy` and `verify_seed_policy` | Author (two policies, signature); Writer (final note); Coordinator (merge + review); then Compute smoke preflight and run |
| `cluster/20261126-03` — pool watch | HTCondor read above; no `dwong` job | recurring | Compute next round |

## D.3c unit branches (as read this round)

| Unit | Branch | Tip |
|---|---|---|
| C4 featurizer | `origin/local-20261211-d3c-c4-featurizer` | `6210b29a261a793b731bc7a079ffd044fedaec33` |
| fixed fixture | `origin/local-20261211-d3c-fixed-fixture` | `b8081b6a4477dc9cb045430a935b90f085ec245f` |
| A5 sidecar digests | `origin/local-20261211-d3c-sidecar-digests` | `d514a6259e3aadc717361bf84b414b29f32decb2` |
| seed namespaces | `origin/local-20261211-d3c-seed-namespaces` | `7cfb99b4c87f3ccf76748a16a3595e7870e7c883` |
| C7 outcome/analysis | `origin/local-20261211-d3c-c7-outcome` | `21405d93905037a0f9c739d1327efb56b0d3b44d` |
| pinned pre-declaration (policy-independent) | `origin/local-20261211-d3c-predeclaration-pins` | `6424341a36a68a3b8d8dc1b165cb9739b42b4bad` |
| C5/C6/C8 (Compute) | `origin/compute-20261211-d3c-c5-c6-c8` | `717f54500c4a30dc8d184e4d3de195fef35406fa` |
| smoke authorization draft | `origin/writer-20261211-03-d3c-smoke-authorization` | `b060b0c0df5d1dbba4c3e9830fc2aeae80cd70fb` |

The pinned pre-declaration names `paper_code_candidate: 717f54500` and
`paper_code_tree: 276e6d92e833852700bdc4dca0022bc924943e15`; it remains
`approved: false` / `frozen: false`. The C5/C6/C8 file hashes are unchanged
from report 227: `d3c_runner.py` `b2faf8db…`, `d3c_audit.py` `dc7493f2…`,
`d3c_placement.py` `2e5d82fe…`, `d3c_tree.py` `863bb247…`.

## Host reads

| Host | Read at (UTC) | Result |
|---|---|---|
| deepthought | `19:27:19` | `condor_q -submitter dwong` empty; `-allusers` 1 running (`friemer` `760341`); 547 slots, 1 Owner / 505 Claimed / 40 Unclaimed / 1 Drain; no `CUDADeviceName` |
| TASL-2 | `19:28:10` | no tmux server; no GPU compute apps; `cpus-0-3`, `cpus-4-7`, `cpus-12-15`, `cpus-16-31`, `gpu0` lease files all free (`fuser`) |
| TASL-7 | `19:27:28` | no tmux server; no GPU compute apps; the same five lease files all free |
| Ada | `19:27:47` | `zli538`; tmux `hfup`, `perm`, `perm2` (other work, untouched); GPUs 0/3/6/7 empty, 1 free 39,287 MiB, 2 free 39,406 MiB, 4 free 39,313 MiB, 5 free 21,808 MiB; no Paper B process; no `a4-predict*` or `*d3c*` root |

## What this round did

1. Fetched `origin` at the start and re-read `canon/README.md`,
   `canon/PAPER_B_PLAN.md`, `canon/COMPUTE.md`,
   `canon/agents/compute/SOUL.md`, PLAN §10 (through the 11 Dec rows) and the
   next-phase runbook (`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
   §1–§2) from published `main`; read the live coordinator `STATE.md` order,
   the Compute cards `20261210-01` / `20261210-02`, `AUTHOR.md` and the latest
   `coord/compute` reports (225–227).
2. Re-read inherited `tasks/compute/20261126-00-takeover.md` and
   `compute/20261126-04`: both conditions they guard are finished on `main`
   (kit c1 disposition and review merged in `166db0eb`; expansion G.1b is
   460/460 determinism PASS with its note published). Neither the kit c1 launch
   path nor G.1b was restarted, and no duplicate remote work was created.
3. Checked the A4 signed-note and PLAN-row state, the refreshed draft hash and
   the `AUTHOR.md` reply status; checked the D.3c unit branch tips, the
   pre-declaration pins and the smoke authorization draft's key block.
4. Checked the live scheduler, sessions, leases and work roots read-only on
   deepthought, TASL-2, TASL-7 and Ada (captures below). No submission, no
   lease, no model call, no label read.
5. Wrote this report and its checksums on a separate task branch and
   fast-forwarded `coord/compute`. No code, evidence, pin or host state was
   changed.

## Decisions made alone

No job was submitted and no host was selected, so there is no placement
decision this round. The read-only checks above are within the Compute SOUL's
allowed diagnostics; no assertion was relaxed and no waiting step was
bypassed.

## What happens next

- **A4:** on the author's signature of the run authorization, publish the
  signed note and PLAN row; Compute then runs the R2-M2 train/dev dry-run and
  the zero-shot A4 prediction on the 6,658 IDs on one RTX 6000 Ada (empty card
  preferred; otherwise free memory ≥ 34,816 MiB), at most two attempts,
  reporting threshold 8 device-h.
- **D.3c:** on the author's two policy choices (`counted_in_w` and `per_call`
  recommended), Writer finalises the engineering-scope note with the code,
  harness, launch-spec and review pins; after its independent review and the
  author's signature, Compute runs the smoke preflight and the eight-campaign
  engineering smoke. The pinned pre-declaration and the C5/C6/C8/Local units
  must be on `main` before the note can bind `paper_commit`.
- **After those:** Gemma attempt 3 is queued after HPO-REF preparation (done)
  and the D.3c smoke, per runbook §2. The pool watch repeats next round.

## Captures

`queue-state.txt`, `deepthought.txt`, `tasl2.txt`, `tasl7.txt`, `ada.txt`,
`auth-state.txt`, `journal-tail.txt`. Checksums are in
`reports/SHA256SUMS-228`. No test suite was run this round because no code
changed; the last code delivery (report 227) recorded focused 51 passed and the
nine-file D.3c suite 156 passed / 2 pre-existing failures.
