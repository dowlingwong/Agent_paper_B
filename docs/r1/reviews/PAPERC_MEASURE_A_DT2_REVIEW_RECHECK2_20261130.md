# Final re-check — Paper C (a) deepthought2 runtime/timing (`compute/20261130-12`, items 1–2)

**Reviewed tip:** `68c19a6564dc276fa4b29c68cf275da267c3faa4` (supersedes `a7d5527a36cebf0e5344766f756a9b147e299039`)
**Base:** `origin/main` `1746c12a61e9e03b82af3473646bcfd5290830c3`
**Prior re-check:** `docs/r1/reviews/PAPERC_MEASURE_A_DT2_REVIEW_RECHECK_20261130.md` at
`ea772974e8ffaeb1ca19725cadba3da9874f2757` (sha256
`b697dc4050abb04b31b6cc673369aeef95fb3db5c9230fdba17fa8ffba3dcf55`)
**Task:** `compute/20261130-12` items 1–2 — runtime/timing attestation and handoff; item 3
(relaunch) not done.
**Reviewer:** the same independent subagent (`review-dt2-12`); I did not write the record. Read-only
on deepthought2 (`ls`, `cat`, `sha256sum`, `diff`, `find`, `stat`, `git status`, `git rev-parse`,
`sha256sum -c`, `lscpu`); no relaunch, no audit, no push, no write to the deliverable branch or the
sealed scene. This re-check adds only this file to the review branch.

**Result: all prior findings are closed.** F8–F11 and the F6 residual are fixed and verified; F1–F7
remain closed from the earlier re-check. The only residual is a harmless compression in the top
Result (it quotes the 64-selection mean as the 63-set's; §3 states the selection precisely) — a
readability note, not a finding.

## Changes at the new tip

`git diff --name-status a7d5527a 68c19a65` is exactly:

- `M docs/r1/reports/paperc_measure_a_dt2_20261130/RECORD.md`
- `M docs/r1/reports/paperc_measure_a_dt2_20261130/commands.sh`

The captures are byte-unchanged from `a7d5527a`: `timing.out` `4de7c10993accf6f2c8beea092bc68b1e55f919d2b08bc5e79f53373a40a2ef0`,
`extra_timing.out` `37f6a58382d5a6191b9be6aea63ec35d7390f0f14b56a6e6b2d9f9962dc36ac3`,
`extra_timing.py` `0274994485a270b0b0b4e7dec2e1d5bf578d3f5b0644184be956d73f1b0be657`.
The new `RECORD.md` is `cb72acc929834f722dba5877906a40fedad04ca09e0ac1b4a8d04a30d65592ad`;
`commands.sh` is `79292be046f55b1b129732ae27f3702646e000cf03a45013e2d38d1c03cf9b39`.

## F8–F11 and F6 dispositions

**F8 (CPU 86 attribution) — closed.** §3 no longer claims CPU 86 was the 81.7 % post-timing CPU. It
now says the 63 set is the 64 selection minus 86, that the subtraction is a size choice for the
"fewer than 64" reading, and that the post-timing aggregate records a chosen-CPU maximum of 81.7 %
but does **not** identify the CPU, so 86 is not claimed to be that CPU. The 63 set is unchanged:
I re-verified it is 63 unique sorted CPUs, excludes 86, equals `set(64) - {86}`, and is 35 node-0 /
28 node-1 (the 64 selection is 36/28); 63 − 16 = 47 free including the 10-CPU reserve, 37 spare.
Informational only: the top Result still compresses the 64-selection mean (1.39 %) as the 63-set's;
§3 is precise, and the difference is immaterial to the decision.

**F9 (2048/4096 replay wording) — closed.** §4.1 now says the 1024-unit `16381…` config "has a
same-config replay series in the sealed journals", and that only the two other configs
(`7ba638…` 2048 units, `a3a35a…` 4096 units) each have one failed row and no same-config replay. I
re-checked the sealed journals: `16381…` has one failed row (seed 10900000, 600.271 s) plus 10
successful replay rows at seeds 10900010–10900019 (walls 560.395 → ~4.45 s); `7ba638…` and
`a3a35a…` each have exactly one failed row and no replay. The corrected sentence matches the
evidence.

**F10 (64-vs-63 wording / reproduction script) — closed.** §3 no longer says "dropping one CPU
cannot change their conservative maximum"; it says the six timings were taken on the 64-CPU
selection, the retry set is 63, and the defensible support is the 18× margin and the 37 spare CPUs.
`commands.sh` now runs `extra_timing.py` after `attest_timing.py` and greps both outputs
(`grep '"timing"' timing.out`, `grep '"config"' extra_timing.out`, plus the summary/host-record
greps). I verified `extra_timing.out` has `"config"` keys for both rows, so the new grep target is
present.

**F11 (residual F4 wording) — closed.** The top Result now says "zero changes to the plan's editable
`train.py`"; §4 and the table use the same scope. §6 now says "no test or evaluation value is used
as evidence here", which is unambiguous: the validation `val_score` is used as a finite-metric
check, the internal test score is not. The label/test qualification ("No Paper B B.2 label/test
partition was read") remains.

**F6 residual ((b) thread-cap handoff / "unaffected" wording) — closed.** §7.3 now says Paper C (b)
"has no job in this round", requires the same four caps for its single-root workers, and says the
requirement is also folded into `compute/20261130-11` §9. I verified the `compute/20261130-11` branch
tip `7db55ea745e205572b1acc1fe722dbfd0f21ea7c` §9 contains the four-cap requirement for (b). The
`-11` §9 still uses the word "unaffected" before stating the caps requirement; that is a minor
wording point in the other record, not a defect in this one — the DT2 record's own wording is
correct.

**F1–F7 — remain closed** as verified in the two prior reviews: the raw timing files are committed
and byte-identical to the live ones; the NUMA/split and spare arithmetic, selection timestamp and
snapshot labelling, label/test and changed-files wording, outlier/sequential timing, and
tracked-clean wording are correct.

## Evidence re-checked

- Runtime `RUNTIME.json` `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`,
  byte-identical to the sealed `runtime.json`; note `f812aa611e…` and sealed plan `3638543c…`
  unchanged; the 8 hash claims in the final `RECORD.md` still match.
- Extra timings: `7ba638…` 1.9362 s, `a3a35a…` 2.9560 s, rc 0, no timeouts, `train.py` unchanged,
  metrics 0.97493/0.977716; committed and live `extra_timing.out`/`.py` hashes identical.
- Sealed scene unchanged: 0 files under
  `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01` are newer than the 11:14 local start;
  `sha256sum -c SHA256SUMS.txt` is OK; `SEAL_STATUS.json` `11647d8269…`, `SHA256SUMS.txt`
  `f42e63afa4…` and `out/STOP.json` `3a1a6e5819…` still match the `compute/20261130-11` stop record.
- Paper checkout `9f8edcc12a313fba89b58c31ead4b6b34982ff72` is clean; harness
  `6adf3859de66c4814fcf376eed59880fbd8eeaf7` is tracked-clean.
- No relaunch, no attempt tree, no sealed write, no audit; the new commit touches only the report
  directory.

## Assessment

The final tip fixes the remaining wording/precision findings without changing any evidence or the
63-CPU set. The record is internally consistent: the 63 set is 63 = 64 − 86 (35 node-0 / 28
node-1, 37 spare after the 16 workers + 10 reserve), the six original timings and the two extra
timings match the live captures, the runtime/note/plan bindings are unchanged, and the sealed scene
is untouched. The only residual is the top Result's compression of the 64-selection mean as the
63-set's, which §3 states precisely; it does not affect the handoff or the retry decision. The record
is acceptable for handoff.

Verdict: ACCEPTED
