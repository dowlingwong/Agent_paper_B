# Independent review — `compute/20261130-02c` D.3 V100S preflight (job `760181`)

**Deliverable branch:** `compute-20261130-02c-d3-preflight-v100s` at
`6fe950651c94e9743586f0dd1cb17c44dcfe3201` (base `origin/main`
`ca54810e068a42f6c14a6e3158e6a7b07061cfbd`).
**Review branch:** `compute-20261130-02c-d3-preflight-v100s-review`.
**Review date:** 2026-11-30 (UTC).
**Verdict: NOT ACCEPTED — one material defect (F1).** The committed capture set is incomplete:
`shasum -a 256 -c captures/SHA256SUMS.txt` exits 1 because three files listed in the manifest are not
in the commit. The PASS itself is substantively corroborated by the 16 committed files and by the live
bytes on deepthought; I found no wrong job ID, host/GPU, hash, stale/edited capture, false PASS, or
hidden request edit. F1 is a packaging/completeness defect, not evidence that the run failed.

## Independence

I did not write this deliverable, `RECORD.md`, or any capture. I worked read-only on the remote
(`ssh deepthought`, only `ls`, `cat`, `sha256sum`, `condor_history`, `condor_q`) and modified only this
review branch by adding this `REVIEW.md`. I did not edit `RECORD.md` or the captures, did not push
`main`, did not submit or remove any job, and did not read sealed/test data or credential files.

## Exact commands run

```sh
# Setup (from the main worktree)
git -C /Users/wongdowling/Documents/agent_paper_B-workers/compute fetch origin
git -C /Users/wongdowling/Documents/agent_paper_B-workers/compute worktree add \
  .worktrees/review-20261130-02c \
  origin/compute-20261130-02c-d3-preflight-v100s \
  -b compute-20261130-02c-d3-preflight-v100s-review

# Deliverable shape
git -C .../review-20261130-02c rev-parse HEAD HEAD^
git -C .../review-20261130-02c log -1 --format='%an <%ae> %ad'
git -C .../review-20261130-02c diff --name-status HEAD^ HEAD

# Manifest (from docs/r1/reports/d3_preflight_v100s_20261130)
shasum -a 256 -c captures/SHA256SUMS.txt
find captures -type f | wc -l
wc -l < captures/SHA256SUMS.txt
grep -c 'SHA256SUMS' captures/SHA256SUMS.txt
git -C .../review-20261130-02c ls-files docs/r1/reports/d3_preflight_v100s_20261130/captures | wc -l
git -C .../review-20261130-02c check-ignore -v \
  .../captures/attempt_760181/preflight.out \
  .../captures/attempt_760181/preflight_v100s.log \
  .../captures/attempt_760181/handback/preflight.log

# Live read-only comparison
ssh deepthought 'ls -la /work/dwong/gridka_route_20261130/preflight_v100s_20261130/; \
  ls -la /work/dwong/gridka_route_20261130/preflight_v100s_20261130/handback/'
ssh deepthought 'cd /work/dwong/gridka_route_20261130/preflight_v100s_20261130 && \
  sha256sum D3_PREDECL_R4_20261127.md p4_probe_spec.json PREFLIGHT_INPUTS.sha256 preflight.err \
  preflight.out preflight.sh preflight_v100s.jdl preflight_v100s.log preflight_v100s.submit \
  trackp_ada_v1.json; sha256sum handback/*'
ssh deepthought 'condor_history 760181 -long' > /tmp/live_hist_760181.txt
diff /tmp/live_hist_760181.txt captures/attempt_760181/condor_history.txt
ssh deepthought 'condor_history 760180 -long' > /tmp/live_hist_760180.txt
for e in 1796016472 1796018797 1796018975 1795998856 1796015647 1796015855; do
  date -u -r "$e" +%FT%TZ
done
ssh deepthought 'cat .../preflight.out' > /tmp/live_preflight.out
ssh deepthought 'cat .../handback/preflight.log' > /tmp/live_handback_preflight.log
ssh deepthought 'cat .../preflight_v100s.log' > /tmp/live_preflight_v100s.log
sed -n '/^D\.3 HTCondor preflight start/,$p' /tmp/live_preflight.out > /tmp/out_checksection.txt
diff -u /tmp/out_checksection.txt /tmp/live_handback_preflight.log
shasum -a 256 /tmp/out_checksection.txt /tmp/live_handback_preflight.log
ssh deepthought 'condor_q 760181; \
  condor_q -all -const '\''PaperBKey =?= "d3-preflight-v100s-20261130-b"'\'' -af ClusterId ProcId JobStatus Cmd'
```

`shasum -a 256 -c` result: 16 entries `OK`, 3 entries `FAILED open or read`, process exit 1.
The live-vs-capture `diff` of `condor_history.txt` was empty (byte-identical), and every live file hash
matched the manifest, including the three files absent from the commit.

## Claim vs evidence

| # | `RECORD.md` claim | Evidence checked | Result |
|---|---|---|---|
| 1 | Job `760181.0`, submitted 2026-11-30T05:27:52Z, flock to TOpAS collector `c03-001-140` | Live `condor_history 760181 -long`: `ClusterId=760181`, `ProcId=0`, `QDate=1796016472` → 2026-11-30T05:27:52Z; `LastRemotePool="c03-001-140.gridka.de"`; captured history is byte-identical to live | PASS |
| 2 | `PaperBKey = d3-preflight-v100s-20261130-b`; submit dir `/work/dwong/gridka_route_20261130/preflight_v100s_20261130` | History `PaperBKey` matches; `Iwd` matches; live submit dir matches | PASS |
| 3 | Match `slot6_4@c03-001-159.gridka.de`; `GPUs_GPU_a0d57069` = Tesla V100S-PCIE-32GB, cap 7.0, driver 580.173.02, 32,494 MB | History `LastRemoteHost`, `AssignedGPUs="GPU-a0d57069"`; live `preflight_v100s.log` slot ad: `GPUs_GPU_a0d57069 = [ Id="GPU-a0d57069"; Capability=7.0; DeviceName="Tesla V100S-PCIE-32GB"; NvidiaDriver="580.173.02"; GlobalMemoryMb=32494 ]` | PASS (live log not committed; see F1) |
| 4 | Request 4 CPUs / 32,000 MB / 20,000,000 KB / 1 GPU; `+RequestWalltime=3600`, normalised 4000 | History `RequestCpus=4`, `RequestMemory=32000`, `RequestDisk=20000000`, `RequestGPUs=1`, `RequestWalltime=4000`, `RequestWalltime_RAW=3600`; `job-ad.txt` has the same five lines (no `AssignedGPUs`) | PASS |
| 5 | Start 2026-11-30T06:06:37Z (`JobStartDate 1796018797`), completion 06:09:35Z (`CompletionDate 1796018975`), 178 s slot-busy, 2 s script | Epoch conversions match exactly; `LastRemoteWallClockTime=178`; live log starts 06:09:32Z and ends 06:09:34Z | PASS |
| 6 | `JobStatus=4`, `ExitCode=0`, normal termination (0) | History `JobStatus=4`, `ExitCode=0`, `ExitBySignal=false`; `handback/exit_status.txt` = `0`; live Condor log `(1) Normal termination (return value 0)` | PASS |
| 7 | v2.2 image `@sha256:49dd9900…75949` started; `/opt/r1/VERSIONS.txt` sha256 `aaa1a304…f0117a` | History `DockerImage` carries that digest; `VERSIONS.sha256` = `aaa1a304…`; live hash matches | PASS |
| 8 | Assigned UUID `GPU-a0d57069-ea24-faba-80a3-3f793a9d6584`; `CUDA_VISIBLE_DEVICES` names it; `device_count=1` | `gpu.csv` UUID matches; live log `cuda_visible_devices=GPU-a0d57069-ea24-faba-80a3-3f793a9d6584 selected_gpu=…`; `torch.txt` `device_count=1` | PASS |
| 9 | `_CONDOR_JOB_AD` has no `AssignedGPUs`; script selected by `CUDA_VISIBLE_DEVICES`; `assigned_gpu_count=1` | `handback/job-ad.txt` has only the five Request lines; live log `assigned_gpu_from_ad=<none>`; `assigned_gpu_count=1` | PASS |
| 10 | GPU model/capability/driver/memory: V100S, 7.0, 580.173.02, 32,768 MiB total, 32,491 MiB free | `handback/gpu.csv`: `5, GPU-a0d57069-…, Tesla V100S-PCIE-32GB, 7.0, 580.173.02, 32768 MiB, 32491 MiB` | PASS |
| 11 | Host enumerates seven V100S cards (0–6); assignment enforced via `CUDA_VISIBLE_DEVICES`; torch sees one; line `5, GPU-a0d57069…` is selected | Live `preflight.out`: `nvidia-smi -L` lists GPU 0–6, all V100S; `gpu.csv` starts `5,`; `torch.txt` `device_count=1`; `CUDA_VISIBLE_DEVICES` is the single assigned UUID. The statement is accurate and not contradictory | PASS (live `preflight.out` not committed; see F1) |
| 12 | `sha256sum -c PREFLIGHT_INPUTS.sha256`: 3/3 OK | `handback/input-hashes.txt`: `trackp_ada_v1.json: OK`, `p4_probe_spec.json: OK`, `D3_PREDECL_R4_20261127.md: OK`; live run of the same three hashes matches | PASS |
| 13 | Input hashes `c249b27e…`, `45ac32a5…`, `68f56dc2…` | `PREFLIGHT_INPUTS.sha256`, `SHA256SUMS.txt`, live `sha256sum`, and the three committed input files all agree | PASS |
| 14 | `python_trackp 3.12.15`; `torch_pin=torch==2.6.0+cu124`; `torch_actual=2.6.0+cu124`; build 2026-11-24T00:30:00Z | `handback/VERSIONS.txt` lines match; `torch.txt` `torch: 2.6.0+cu124` | PASS |
| 15 | `trackp_gpu_freeze_sha256=50238e5a…`; `env3_sorted_diff=empty` | `handback/VERSIONS.txt` lines match | PASS |
| 16 | `cuda_available: true`, `cudnn 90100`, `device_count: 1`, `device_name: Tesla V100S-PCIE-32GB`, `torch: 2.6.0+cu124` | `handback/torch.txt` matches line-for-line | PASS |
| 17 | `exit_status.txt=0`; `preflight.err` empty with sha256 `e3b0c442…b855` | `exit_status.txt` = `0`; `preflight.err` is 0 bytes, sha256 = `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | PASS |
| 18 | Script sha256 `8cfdae56…`; JDL sha256 `4e9947f6…` | Manifest, committed files, and live files all agree | PASS |
| 19 | `preflight.out` is byte-identical in its check section to `handback/preflight.log`; both end `…06:09:34Z` | Live files: from `D.3 HTCondor preflight start` onward, `preflight.out` and `handback/preflight.log` are identical (sha256 `ce8404bdaade…80a6e` for the check section = the manifest's `handback/preflight.log` hash). **Neither file is committed**, so this claim is not checkable from the tree | NOT VERIFIABLE FROM TREE (F1); true live |
| 20 | No A100 in-container PASS claimed | `RECORD.md` lines 58–60 explicitly say `760180` matched an A100 but its GPU/input/torch checks never ran, and that this record does not assert an A100 pass. `760180` history confirms `ExitCode=1` on `slot1_3@c03-001-167` with A100 requirements | PASS |
| 21 | D.3a stays on Ada rev 7; no sealed/test data or evidence result | The commit adds only `docs/r1/reports/d3_preflight_v100s_20261130/**`; no D.3a file changes. `RECORD.md` lines 9–10, 64–66 say D.3a stays on Ada and sealed inputs were not used. The captured inputs are the non-sealed 27 Nov fixtures/template/design doc; no sealed/test payload is present | PASS |
| 22 | No duplicate V100S preflight queued; `760181` terminal | `condor_q 760181` → 0 jobs; `condor_q -all -const 'PaperBKey =?= "d3-preflight-v100s-20261130-b"'` → no rows; live `dwong` queue has 0 rows | PASS |
| 23 | "No request field was edited to obtain the match" | `760180` and `760181` have identical `RequestCpus=4`, `RequestMemory=32000`, `RequestDisk=20000000`, `RequestGPUs=1`, `RequestWalltime=4000` (`_RAW=3600`) and identical image digest. `760181` is a new submission whose `Requirements` target the V100S class (no machine pin) versus `760180`'s A100/`c03-001-167`; the captured JDL shows this. No hidden request edit | PASS (wording nit F4) |

## Findings

### F1 (material) — three manifest-listed captures are missing from the commit

`shasum -a 256 -c captures/SHA256SUMS.txt` fails with exit 1:

```
captures/attempt_760181/handback/preflight.log: FAILED open or read
captures/attempt_760181/preflight_v100s.log: FAILED open or read
captures/attempt_760181/preflight.out: FAILED open or read
shasum: WARNING: 3 listed files could not be read
```

The manifest has 19 entries, but the branch contains only 16 capture files
(`find captures -type f | wc -l` = 17 including `SHA256SUMS.txt`; `git ls-files …/captures | wc -l` =
17). The three missing paths are exactly the three failures above. All three exist in the live submit
directory with sha256 values that match the committed manifest:

| Missing path | sha256 (live, matches manifest) |
|---|---|
| `captures/attempt_760181/handback/preflight.log` | `ce8404bdaade30059b88d1a03fd3d43631272bee2de7fc36544258074dd80a6e` |
| `captures/attempt_760181/preflight_v100s.log` | `982d81acd26e4094bbc1d440d095b266e862cb4760644b4801fa5bc388d6fd23` |
| `captures/attempt_760181/preflight.out` | `2973078bc9ad6a83c959b889c89f91019db7196f8b142911be61b7c25915ebc1` |

Cause: `.gitignore` rules `*.log` (line 3) and `*.out` (line 4) silently excluded them from `git add`;
`git check-ignore -v` confirms all three. This is inconsistent with the repo's own prior round
(`docs/r1/reports/d3_preflight_retry_20261130/captures/attempt_760180/` contains force-added
`preflight.out`, `preflight_a100.log` and `handback_preflight.log`).

Effect: the deliverable's own stated inventory check fails, and two `RECORD.md` claims that depend on
these files — the slot-ad `GPUs_GPU_a0d57069` attribute (line 20) and the `preflight.out` /
`handback/preflight.log` byte-identity (line 47) — are not verifiable from the committed tree. This is
a missing capture, which the review scope treats as material, so the deliverable is not accepted as
committed. The live bytes show no fabrication or stale content: all 16 committed captures are
byte-identical to live, and the three missing files match their manifest hashes live.

Fix (mechanical): force-add the three files (`git add -f …`) and re-run the manifest; or rename them
out of the ignored patterns and update the manifest and `RECORD.md` references. Then re-review the
manifest and the line-47 claim.

### F2 (minor) — manifest-check location is misstated

`RECORD.md` line 74 says the capture manifest was checked with `shasum -a 256 -c` "on the submit side".
The submit directory has no `captures/` tree, and the manifest's paths are repository-relative; as
delivered the check fails (F1). The sentence should say it was run in the committed report directory
after all captures were added.

### F3 (minor) — two GPU-memory figures are not source-labelled

`RECORD.md` line 20 says `32,494 MB` (this is the slot ad's `GlobalMemoryMb`), while line 36 says
`32,768 MiB total / 32,491 MiB free` (from `nvidia-smi`). Both are real and correctly sourced, but the
proximity of `32,494` and `32,491` without a source label invites a false "hash/measurement mismatch"
reading. A parenthetical source would remove the ambiguity.

### F4 (minor) — "retry" wording glosses the requirement change

`760181` is a new submission targeting the V100S class; `760180` targeted an A100 on
`c03-001-167`. The `request_*` fields and image digest are identical (verified), so line 28's "no
request field was edited" is literally true and there is no hidden request edit. However, calling
`760181` "the retry attempt" without noting that `Requirements` changed (A100 + machine pin → V100S,
no machine pin) could mislead a reader into thinking the same JDL was re-queued. The captured JDL
makes the change auditable; a one-line disclosure in `RECORD.md` would be clearer.

## What I could not verify

- I did not re-execute the container or re-run the torch/GPU checks; I verified the captured and live
  artifacts, their hashes, and the Condor terminal state. The in-container results are strong
  (`exit_status=0`, explicit assertions in `preflight.sh`), but they are a single run.
- I did not pull the GHCR image or verify its manifest independently; I verified that the digest in
  the JDL, the job ad, and `RECORD.md` agree (`49dd9900…75949`).
- I did not inspect the live execute-directory `_CONDOR_JOB_AD` (the execute dir is gone); I verified
  the captured `job-ad.txt` has no `AssignedGPUs` line and the live log shows
  `assigned_gpu_from_ad=<none>`.
- I did not audit D.3a's Ada state beyond confirming this commit changes no D.3a files and that
  `RECORD.md` makes no A100 in-container pass or evidence claim; D.3a is out of scope for this unit.
- I did not verify the three missing captures from the committed tree (F1); I verified them only from
  the live submit directory, where their bytes match the manifest.

## Residual risk

- If the deepthought submit directory is cleaned before the three missing captures are force-added,
  the repo will have no copy of `preflight.out`, `preflight_v100s.log`, or `handback/preflight.log`,
  and the line-47 claim becomes permanently unverifiable. The live copies existed and matched at
  review time (2026-11-30T06:21Z).
- The `*.log`/`*.out` ignore rules will silently drop similar captures in future report commits unless
  the author force-adds them.
- No other residual risk was found: job ID, slot, GPU model/UUID, driver, request shape, image digest,
  input hashes, torch stack, empty stderr, and exit 0 are all corroborated by independent live bytes,
  and the PASS is not contradicted by any evidence I saw.

## Bottom line

The run itself is well evidenced: `760181.0` completed with exit 0 on
`slot6_4@c03-001-159.gridka.de`, on assigned `GPU-a0d57069` (Tesla V100S-PCIE-32GB, cap 7.0, driver
580.173.02), with 3/3 input hashes OK and the expected torch/CUDA stack. The single blocking defect is
F1: the delivered capture inventory is incomplete and its own manifest check fails. Fix F1 and the
deliverable should be acceptable; no material evidence defect was found in the run itself.

*I did not write this deliverable. I reviewed it independently and modified only this `REVIEW.md` on
the review branch.*

---

## Re-check addendum (2026-11-30T06:24Z) — new deliverable tip `8eee0491`

**Verdict on the re-check: ACCEPTED.** F1–F4 are closed; no material defect remains and no new
finding was raised. The original **NOT ACCEPTED** finding above is kept unchanged as the record of
the first review.

### What changed

The deliverable branch is now `8eee0491a24dd8b7356d889768680af88aa3f6fe`, a fast-forward from the
originally reviewed tip `6fe950651c94e9743586f0dd1cb17c44dcfe3201` (the new commit's parent is exactly
`6fe950651`; `git merge-base --is-ancestor 6fe950651 8eee0491` succeeds). `git diff --name-status
6fe950651..8eee0491` shows only:

- `M docs/r1/reports/d3_preflight_v100s_20261130/RECORD.md`
- `A docs/r1/reports/d3_preflight_v100s_20261130/captures/attempt_760181/preflight.out`
- `A docs/r1/reports/d3_preflight_v100s_20261130/captures/attempt_760181/preflight_v100s.log`
- `A docs/r1/reports/d3_preflight_v100s_20261130/captures/attempt_760181/handback/preflight.log`

No existing capture was modified, and the original 16 capture blobs are unchanged.

### Independent re-check of the committed tree

I fetched `origin`, verified the new tip and its parent, then extracted the exact committed tree with
`git archive 8eee0491 docs/r1/reports/d3_preflight_v100s_20261130 | tar -x -C <tmp>`; the manifest
run below is on those committed blobs, not on a working tree.

```sh
git -C ... fetch origin
git ls-remote origin compute-20261130-02c-d3-preflight-v100s
git log -1 --format='%H %P %s' 8eee0491
git merge-base --is-ancestor 6fe950651 8eee0491
git diff --name-status 6fe950651..8eee0491
git archive 8eee0491 docs/r1/reports/d3_preflight_v100s_20261130 | tar -x -C <tmp>
cd <tmp>/docs/r1/reports/d3_preflight_v100s_20261130
wc -l < captures/SHA256SUMS.txt
find captures -type f | wc -l
grep -c 'SHA256SUMS' captures/SHA256SUMS.txt
shasum -a 256 -c captures/SHA256SUMS.txt
shasum -a 256 RECORD.md captures/SHA256SUMS.txt \
  captures/attempt_760181/preflight.out \
  captures/attempt_760181/preflight_v100s.log \
  captures/attempt_760181/handback/preflight.log
sed -n '/^D\.3 HTCondor preflight start/,$p' captures/attempt_760181/preflight.out \
  > /tmp/committed_out_checksection.txt
diff -u /tmp/committed_out_checksection.txt captures/attempt_760181/handback/preflight.log
ssh deepthought 'cd /work/dwong/gridka_route_20261130/preflight_v100s_20261130 && \
  sha256sum preflight.out preflight_v100s.log handback/preflight.log'
```

Results:

- `shasum -a 256 -c captures/SHA256SUMS.txt` → **19/19 `OK`, 0 failed, exit 0** (previously 16 OK +
  3 `FAILED open or read`, exit 1).
- Manifest: 19 entries; 19 capture files (20 files including `SHA256SUMS.txt`); `grep -c SHA256SUMS`
  = 0 (no self-reference); manifest sha256
  `00113d3eefefd299b3eecbfb6637ea31eada5635ec8f431852f168211e77d041`.
- New capture hashes (committed = live deepthought, freshly re-queried):
  - `preflight.out` = `2973078bc9ad6a83c959b889c89f91019db7196f8b142911be61b7c25915ebc1`
  - `preflight_v100s.log` = `982d81acd26e4094bbc1d440d095b266e862cb4760644b4801fa5bc388d6fd23`
  - `handback/preflight.log` = `ce8404bdaade30059b88d1a03fd3d43631272bee2de7fc36544258074dd80a6e`
  All three match the manifest entries and the live submit directory.
- The line-47 claim is now checkable from the tree: from `D.3 HTCondor preflight start` onward,
  `preflight.out` and `handback/preflight.log` are byte-identical (`diff` empty; both sha256
  `ce8404bdaade30059b88d1a03fd3d43631272bee2de7fc36544258074dd80a6e`; both end
  `D.3 HTCondor preflight end 2026-11-30T06:09:34Z`).
- `RECORD.md` sha256 = `886c19592dc0411c353afe3638d99011aa20d085534c0aa8a6296f60d713198e`, matching the
  value stated in the re-check request.

### Closure of F1–F4

| Finding | Status | Evidence |
|---|---|---|
| F1 — three manifest captures missing | **CLOSED** | All three force-added; committed-tree manifest 19/19 OK; committed bytes equal live bytes; line-47 claim now verifiable from the tree |
| F2 — manifest-check location misstated | **CLOSED** | RECORD now says `shasum -a 256 -c captures/SHA256SUMS.txt` from the report directory against the committed tree, and explains the `*.log`/`*.out` ignore rule and `git add -f` |
| F3 — unlabelled GPU-memory figures | **CLOSED** | RECORD now labels slot-ad `GlobalMemoryMb = 32,494` and `nvidia-smi` 32,768 MiB total / 32,491 MiB free separately |
| F4 — "retry" wording glossed the requirement change | **CLOSED** | RECORD now states 760181 is a new V100S submission with unchanged `request_*`/image but V100S `Requirements` in place of 760180's A100/`c03-001-167` target, not a resubmission of an unchanged request |

### Spot-check of unchanged claims

The job/GPU/exit/hash facts from the original review remain supported by the same committed blobs:
`760181.0`, `JobStatus=4`, `ExitCode=0`, `slot6_4@c03-001-159.gridka.de`,
`AssignedGPUs=GPU-a0d57069`, V100S cap 7.0 driver 580.173.02, `CUDA_VISIBLE_DEVICES` = that UUID,
`torch 2.6.0+cu124`, `device_count=1`, inputs 3/3 OK, `VERSIONS.txt` sha `aaa1a304…`, JDL image
`49dd9900…75949`, empty `preflight.err`, `exit_status=0`. No A100 in-container pass is claimed; D.3a
stays on Ada; no sealed/test data is claimed. The prior residual risk (logs lost if the live submit
directory were cleaned) is removed because the three logs are now committed.

### Remaining findings

None. No material defect and no minor was left open on the re-checked tip.

The sha256 of this `REVIEW.md` at the pushed review tip is recorded in `REVIEW.md.sha256` in the same
commit and in the re-check return; it is re-computable with `shasum -a 256 REVIEW.md`.
