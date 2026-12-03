# Independent review — `compute/20261203-03` Paper C E2 a03 production launch

Reviewer identity: `a03-reviewer`, a fresh independent reviewer. I did **not** write this record, its
captures, launcher, or the code under review. I worked read-only on the remote hosts: the only file I
created is this review; I did not modify remote files, submit a job, re-run anything, or read any
relevance/audit/label value. Remote commands were read-only (`sha256sum`, `git status`, `ps`, `stat`,
`nvidia-smi`, `fuser`, `/proc`, `tmux ls`, `grep` of lifecycle lines only).

- **Reviewed deliverable tip:** `0c201fc6a203ac5165359a6c5439360ad5b8355b`
  (`compute-20261203-03-e2-a03-launch`), confirmed as `origin` tip.
- **Base:** `origin/main` `9560d26a4f6894562f87e755698c214c7a1d7ff3`; it is the direct parent of the
  deliverable and the only commit over it is the record commit (7 record files added).
- **Queue:** `origin/coord/coordinator` `b6f1c38cd8b99a90491a1f49499390d1f1d25add` (task-card commit).
- **Task card:** `tasks/compute/20261203-03-e2-a03-launch.md` at `b6f1c38`, sha256
  `14ddfc4a514210daf01a3032dd2bbbf3e539bed6d945380be24e3d6826785614`.
- **Record:** `docs/r1/reports/e2_a03_launch_20261203/RECORD.md`, sha256
  `ac1d18d667d02b610d93828d8fddb27091e6fc380cafd339313b28759424e571` (matches the tip).
- **Review worktree:** `.review-a03-20261203`, branch
  `compute-20261203-03-e2-a03-launch-review` at the deliverable tip plus this review only.

## 1. Authority, base and queue

| Item | Check |
|---|---|
| Signed note `docs/r1/authorizations/paperc_digits_e2_pilot_a03_20261202.md` | sha256 `11124e32256d11530686fba75120a36cd591ff0dd8ca3274067a05b245b43ec7` on `origin/main` `9560d26a`; matches the record and the card. **PASS** |
| Spec `docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json` | sha256 `4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088`; matches the record, the card, the remote output `spec.json`, and the `preflight.out` `spec_sha256`. **PASS** |
| Binding review `docs/r1/reviews/PAPERC_DIGITS_E2_A03_BINDING_REVIEW_20261202.md` | sha256 `d811a67b13c4c9188f37b9c1dcd0281c01b9e0717ab6266fda626a845f36ea9e`; matches. **PASS** |
| Preflight binding `docs/r1/reports/e2_a03_samehost_preflight_20261202/E2_A03_PREFLIGHT_BINDING_20261202.md` | sha256 `683f2d9e18fad19de20036605c2bbad5086b53cd02e25ddd71931ae7ee6cb13d`; matches. **PASS** |
| PLAN row `R1-PAPERC-E2-A03-LAUNCH` | present once on `origin/main` `9560d26a`; note `approved: true`. **PASS** |
| `origin/main` `9560d26a` vs card's `e62be027` | `e62be027` is an ancestor of `9560d26a`; the intervening 4 commits change exactly 5 files, all under `docs/` (`G5_TAILS_PREREG_AMENDMENT_DRAFT`, `POST_G5_READINESS`, `T1_TRAINDEV_RELEASE_BINDINGS_DRAFT`, `T1_TRAINDEV_RELEASE_CHECKLIST`, `T1_RELEASE_STOP_ROSTER_REVIEW`). No code/config path. The note, spec, binding review and preflight binding are byte-identical across the range. **PASS: docs-only descendant.** |
| Executable checkout | remote `/ceph/dwong/paperc_a03_20261202/paper` HEAD `b4f14a2b0b2c6ab23d5545302c7355848d5ceb3f`, `git status --porcelain` empty. **PASS** |
| Harness | remote `/work/dwong/paperb/src/autoresearch_harness` HEAD `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`, clean; no tracked diff and no untracked or ignored files under `src`, `nodes/digits_mlp`, `configs/nodes`. **PASS** |
| Record base/queue | record's base `9560d26a` is the parent; queue `b6f1c38` exists and carries the card. See m1 for the queue tip's post-launch advance. |

## 2. Record bytes and `captures/SHA256SUMS`

`captures/SHA256SUMS` (sha256 `48fe4d87cf45b5c904b266dd8a0d77d8f6c459540aae88c96821d2d891d81e8f`) has
six entries. Running `sha256sum -c SHA256SUMS` in `captures/`:

```
run_a03.sh: OK
identity.json: OK
admission_ready.json: OK
gpu_apps_at_ready.txt: OK
status_launch.txt: OK
preflight.out: No such file or directory
```

The five present captures hash to the cited values, but the manifest **does not verify**: `preflight.out`
is listed and absent from the branch (`git ls-tree -r 0c201fc6a` has only the five present files and
`SHA256SUMS`). See M1.

The record's other cited hashes check out:

| Cited value | Independent check |
|---|---|
| Launcher `8b08cdd8…6d6c` | capture `run_a03.sh` and remote `/ceph/dwong/paperc_a03_20261202/prod/run_a03.sh` both sha256 `8b08cdd80ee908bbbe7f16b3c1f8a73d883333176fdce990ec20cd61196f6d6c`. **PASS** |
| a01 `STOP.json` / `SEAL_RECEIPT.json` | `33375320…99a64` / `f235a102…ab7c02`; match. STOP class `WindowClosed`, `completed_roots` 20. **PASS** |
| a02 `STOP.json` / `SEAL_RECEIPT.json` | `41b5f4b8…60538` / `4822823a…8e4f2`; match. STOP class `WindowClosed`, `started_roots` 1 and `root_coverage["54000"]="partial"`. **PASS** |
| `manifest.json` `c65bb4d9…9265` | remote output `c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265`, 182,373 B; equals the spec's `manifest_sha256`; manifest lists 60 roots. **PASS** |
| `spec.json` `4faa25a3…088` | remote output sha256 `4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088`; limits `manager_calls_total=4386`, `cpu_executions_total=12515`, `roots=60`, `paper_commit=b4f14a2b`, `harness_commit=a3fedbbd`. **PASS** |
| `authorization.json` `25a9d9b1…4940` | remote output sha256 `25a9d9b1efd399ceef83b13e7bc4f2e3b8739f24900b42314d6b9ba2e6f64940`. **PASS** |
| `charges.jsonl` `1925a4eb…380` | the first 161 bytes of the live append-only file (its size in `status_launch.txt`) give exactly `1925a4eb8d1d019819ffc8b4519581c63dfca6a92c4fd9244a636ebb8850c380`; the file has since grown. **PASS (capture-time)** |
| GGUF `2959c1b0…501b75`, server `1d01aca7…356609`, libraries `88cf04cd…bff4` | `identity.json`/`preflight.out`/`admission_ready.json` carry these; remote `llama-server` hashes to `1d01aca7…356609` and `receipts/libs_manifest.txt` to `88cf04cd…bff4`; GGUF size 19,598,489,952 B. **PASS** |
| Worker package list `a089bbf1…16d3` | `preflight.out` `worker_runtime.package_list_sha256` and worker python path match. **PASS** |
| `preflight.out` `a10f39b4…0cff` | remote `/ceph/dwong/paperc_a03_20261202/prod/receipts/preflight.out`, 2,962 B, sha256 `a10f39b4990e62557b453e5e2832742339fc0793dd8353a38bd47a391a310cff`; **the file is not in the branch**. See M1. |

## 3. Live launch on `deepthought2` (read-only snapshots 13:26Z–13:31Z)

| Claim | Evidence |
|---|---|
| tmux `e2-a03-runner-20261203`, pane `3815956` | session present; pane pid `3815956`, command `bash`, one `e2-a03` session only. |
| Launcher `/bin/bash /ceph/dwong/paperc_a03_20261202/prod/run_a03.sh` pid `3815956` | `ps` confirms exact argv; started 14:20:37 local (13:20:37Z). |
| Server pid `3817477`, card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`, `gpu0.lock` | `ps` confirms pid; `nvidia-smi` shows pid `3817477` on card 0 with 21,582 MiB; `/proc/3817477/fd/9` → `/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock`; `fuser` shows `3817477` holding it. |
| Watcher pid `3817855` | `ps` confirms `e2_route_watch.py … --attempt-id 20261201T1430Z-a03 --interval 3`; affinity `0-62`; start tick `543395493`; boot id `35895e6e-a3e6-4cb7-bebd-b40151f32704`. |
| Runner `python3 -m paperc.e2_pilot_run` alive, pid `3819634` | `ps` confirms exact module invocation and alive state. |
| Admission `/ceph/dwong/paperc_digits_e2_dispatch_20261201T1430Z-a03/admission.json` ready, generation 0, `paper_b_clear: true`, `server_host: deepthought2`, no `supervisor_state_path` | live JSON has `route_state=ready`, `route_generation=0`, `paper_b_clear=True`, `server_host=deepthought2`, no `supervisor_state_path` key; `gguf_identity==gguf_path_identity` and `server_identity==server_path_identity`; `server_pid=3817477`, `compute_job_id=e2-a03-runner-20261203`. |
| Output `manifest.json` `c65bb4d9…9265`, `spec.json` `4faa25a3…088`, no STOP | remote output matches both full hashes; no `STOP.json`, no `job_record.json`, no `diagnostics.json`, no output `SHA256SUMS`, no seal directory yet. |
| Server start ticks / affinity | `/proc/3817477/stat` starttime `543394454`; `taskset -pc` `0-62`. Matches identity. |

At 13:26:14Z the four pids were `3815956`, `3817477`, `3817855`, `3819634`; at 13:30:59Z the same four
were still alive. No pid changed during the review, so there is no post-launch substitution question.
The job has progressed from one root directory at capture to three roots at 13:30Z; no STOP yet. That is
normal post-launch progression, not a defect.

## 4. No duplicate a03 work

`$PAPERB_COMPUTE_STATE/round.json` (round `81c7d7a14ffc45e89550e259fa38eb71`, journal time
`2026-12-03T13:14:21+00:00`) has exactly one production a03 intent:
`(host=deepthought2, kind=tmux, key=e2-a03-runner-20261203, status=submitted, task=compute/20261203-03)`.
The older a03 entries in the journal (`e2-a03-gguf-20261202`, `e2-a03-server-20261202`,
`e2-a03-watch-20261202`, `e2-a03-preflight2..6-20261202`, `e2-a03-servercopy-20261202`) are preflight/
setup intents from `compute/20261202-08`, all `status=submitted`, and none is a live a03 runner/root.
`tmux ls` on `deepthought2` shows one `e2-a03-runner-20261203` session; the other sessions are unrelated
(`jepa_a10_guard_d2`, `mem_sample_G1_jobA/B`) and hold no a03 process. **PASS.**

## 5. Reporting discipline and the disclosed precondition-only start

No relevance/audit/label value is present in `RECORD.md` or the copied captures. A targeted grep matches
only category/process words (`label-free preflight`, the policy phrase in §8) and hashes; the captured
files are process ids, sizes/hashes, timestamps, GPU memory, lease/admission state and a root count. The
record §6 accurately says the launcher log is not copied and its metric lines are not reported.

The remote launcher log was inspected only through its lifecycle lines (START / STOP / CLEANUP /
PRECONDITIONS / PREFLIGHT / DISPATCH), not its worker metric lines:

- `13:20:06Z A03_START …`; `13:20:06Z === preconditions ===`; `13:20:06Z STOP watcher already
  running`; `13:20:06Z CLEANUP start rc=2`; `13:20:08Z CLEANUP done`.
- The cleanup's `stop_capture.txt` at `13:20:08Z` shows port `CLOSED`, lease `FREE`, card 0 `0 MiB`, card
  1 only the foreign `847292` process, and no our `llama-server`/watcher; the only matched process is
  the outer `bash -c tmux new-session …` command `3815208` whose text contains the literal
  `e2_route_watch.py`. This supports the record's false-pgrep-match explanation.
- The output paths were created later: output dir at 13:22Z, dispatch dir at 13:21Z, scratch at 13:23Z;
  the seal dir is still absent. The first start therefore created no server/watcher/GPU allocation or
  output path, as claimed.
- `13:20:38Z A03_START …`; `13:21:36Z PRECONDITIONS_PASS`; `13:21:36Z === start server ===`;
  `13:21:36Z SERVER_PID=3817477`; `13:21:44Z SERVER_READY`; `13:21:46Z WATCHER_PID=3817855`;
  `13:21:51Z ADMISSION_READY`; `13:22:55Z PREFLIGHT_PASS`; `13:22:55Z DISPATCH_RECHECK_PASS`;
  `13:22:55Z === launch ===`. The precondition load line is `6.03, 6.03, 5.92`; the dispatch recheck
  `LOAD 7.14` (ceiling 64). The real start is exactly as recorded.

The record's §5 says the first start was a "tmux start"; the surviving session was created at
`13:20:38Z` and the first session exited at `13:20:08Z`. The log and stop capture show the first
invocation did run and exit, so this is consistent; a wording tweak to "first tmux invocation (session
exited)" would remove the only apparent ambiguity. Not a substantive defect.

## 6. Paper B priority

TASL-2 `2027032` is alive (Forest Cover addendum-4 `campaigns-wave1`; child `2027597` still in the
campaign engine) and holds `/home/dowling/r1_locks/gpu0.lock`; TASL-7 `3736190` is alive and holds the
same-named lock there, and the TASL-7 server record still names `pid 3736340`. No Paper B process or
request is on `deepthought2`; the only foreign card-1 process is `bmaier`'s unrelated ML job `847292`,
which was not touched. The record's "leases held by 2027032 / 3736190" is accurate. **PASS.**

## Findings

### Must-fix

**M1 — `captures/SHA256SUMS` lists `preflight.out`, but the file is absent; `sha256sum -c` fails.**
`captures/SHA256SUMS:2` gives `a10f39b4…0cff  preflight.out`; `git ls-tree -r 0c201fc6a` has no
`docs/r1/reports/e2_a03_launch_20261203/captures/preflight.out`; running `sha256sum -c SHA256SUMS` in
`captures/` reports five OK and `preflight.out: No such file or directory` (exit 1). The remote file does
exist at `/ceph/dwong/paperc_a03_20261202/prod/receipts/preflight.out`, 2,962 B, with exactly the cited
sha256, and the launcher log records `PREFLIGHT_PASS` at `13:22:55Z`; the record's cited value is
therefore correct and the preflight claim is independently supported. But the branch does not contain
the only committed artifact for the label-free preflight, and the record's own integrity manifest is
not self-verifying. **Fix:** copy the 2,962 B `preflight.out` into `captures/` (it is metadata only:
admission, manifest/spec hashes, code commit and worker runtime; it contains no label value) so all six
entries verify, or remove the line and state that the preflight output is remote-only; then re-run
`sha256sum -c`. Until one of those is done, the record overstates its committed capture bundle.

### Minors

**m1 — the record's queue SHA is not the coordinator tip at record-commit time.** `RECORD.md:12` names
`origin/coord/coordinator` `b6f1c38…`, but that branch had already advanced to `21c10b647…` at
14:19:37 +0100 (the record commit is 14:25:25 +0100). The advance is only the T1 `origin/main` docs
merge; `git diff b6f1c38..21c10b647 -- tasks/compute` is empty, the task card is still byte-identical at
`b6f1c38`, and no newer Compute card exists. The substantive "no newer Compute card" claim holds; reword
"Queue" as the card/authorization tip or note the later docs-only merge.

## Discrepancies and live-state notes (not defects)

- `charges.jsonl` has grown from its 161 B capture state to 5,882 B at 13:30Z; the first 161 bytes still
  hash to `1925a4eb…380`, so the record's capture-time hash is supported. Output root count is 3 at
  13:30Z versus 1 at the 13:24:53Z capture. No STOP yet. Normal post-launch progression.
- `origin/coord/coordinator` is now `21c10b647` (see m1); the deliverable branch is unchanged at
  `0c201fc6a`.
- The four launch pids were unchanged at 13:30:59Z; the launch-time claim is supported by the live
  records and no post-launch pid-change judgement is needed.

## Data handling

No relevance outcome, audit value or label value was read or reported. The remote launcher log was
queried only for lifecycle markers; no worker search-metric line was copied into this review. The record
and captures were inspected as metadata only.

VERDICT: NOT ACCEPTED
