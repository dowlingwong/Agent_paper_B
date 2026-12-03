# Addendum R2 — `compute/20261203-03` Paper C E2 a03 launch (M1 + m1 re-check)

Reviewer identity: `a03-reviewer`, the same fresh independent reviewer as R1. I did not write the
record, its captures, the launcher or the code. This re-check was read-only on `deepthought2`; the only
file I created is this addendum. No relevance/audit/label value was read or reported.

- **Previous reviewed tip:** `0c201fc6a203ac5165359a6c5439360ad5b8355b` (R1 review at `941c13c2e`).
- **New reviewed tip:** `09ce906ce6ab762f4bbd2698d96445aaf30c3631`
  (`compute-20261203-03-e2-a03-launch`), confirmed as `origin` tip. Its direct parent is the old tip
  `0c201fc6a`; the old tip is unchanged and is an ancestor.
- **Fix commit:** `09ce906ce` — "compute/20261203-03: review M1 — commit the preflight capture
  (gitignore *.out); m1 queue advance note".
- **Review branch:** `compute-20261203-03-e2-a03-launch-review`, addendum commit on top of `941c13c2e`.

## 1. M1 — CLOSED

`captures/preflight.out` is now committed at `09ce906ce` (2,962 B, one JSON line) with sha256
`a10f39b4990e62557b453e5e2832742339fc0793dd8353a38bd47a391a310cff`, exactly the value already listed in
`captures/SHA256SUMS:2` and cited in `RECORD.md:65`. The file was force-added despite `.gitignore:4`
(`*.out`); `git check-ignore` still names the ignore rule, but the file is tracked in the tip's tree.

Running `sha256sum -c SHA256SUMS` against an archive of the new tip's `captures/`:

```
run_a03.sh: OK
preflight.out: OK
identity.json: OK
admission_ready.json: OK
gpu_apps_at_ready.txt: OK
status_launch.txt: OK
exit=0
```

The added file is metadata only: top-level keys `admission`, `code_commit`, `manifest_sha256`,
`spec_sha256`, `worker_runtime`; it carries `manifest_sha256 = c65bb4d9…9265`, `spec_sha256 =
4faa25a3…088`, `code_commit = b4f14a2b…`, `worker_runtime.package_list_sha256 = a089bbf1…16d3`, and
`admission.server_host = deepthought2` / `route_state = ready`. It contains no label, audit or
relevance value. **M1 closed.**

## 2. m1 — CLOSED

`RECORD.md:12-17` now reads that `b6f1c38…` was the coordinator tip **at launch**, and that at this
record's commit the branch had advanced to `21c10b647f84410b7cd31abb50674bd74946d8df` by the T1-release
docs merge, with "its only change is two `STATE.md` lines, `git diff b6f1c38..21c10b647 -- tasks/compute`
is empty and the launch card is byte-identical."

Independent check: `git diff --stat b6f1c38..21c10b647` is exactly `STATE.md | 2 ++` (2 insertions);
`git diff --name-status b6f1c38..21c10b647 -- tasks/compute` is empty; the task card at both commits is
byte-identical. The paragraph is accurate. **m1 closed.**

## 3. No other bytes changed

`git diff --name-status 0c201fc6a..09ce906c` is exactly:

```
M  docs/r1/reports/e2_a03_launch_20261203/RECORD.md
A  docs/r1/reports/e2_a03_launch_20261203/captures/preflight.out
```

`--numstat` is `4 1 RECORD.md` and `1 0 captures/preflight.out`. The full `RECORD.md` diff is only the
queue paragraph (old lines 12-14 → new lines 12-17); the authority table, captures list, admission,
launch, first-start disclosure, reporting-discipline and next-action sections are unchanged byte for
byte. `captures/SHA256SUMS` is byte-identical (`48fe4d87…e8f`); its `preflight.out` line was already
correct, which is why it needed no edit. No other record or capture file changed.

The record's old/new hashes are `ac1d18d6…e571` (old) and `fa372b02…7500` (new); the new hash differs
only by the queue paragraph. The added `preflight.out` is the same 2,962-B file that exists at
`/ceph/dwong/paperc_a03_20261202/prod/receipts/preflight.out` with the same hash.

## 4. Live launch still supports the launch-time record

At `2026-12-03T13:32:57Z` the four recorded processes were still alive with unchanged pids:
launcher `3815956`, server `3817477`, watcher `3817855`, runner `3819634`; the server still holds
`gpu0.lock` on card 0 `GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`; one `e2-a03-runner-20261203` tmux
session; output root count 3; no `STOP.json` and no seal directory yet. The added capture and the
queue note do not change any launch-time claim, and the launch-time claim remains supported by the live
records. Progression from the capture-time one root to three roots is normal and is not a defect.

## 5. Findings

None. M1 and m1 are both closed. No new must-fix or minor finding arose from the fix commit; the
force-added capture is metadata-only, and the only record edit is the accurate queue clarification.

## Data handling

This re-check read only local git objects/archives and remote process/file metadata. It did not read
any relevance, audit or label value, and did not copy any worker metric line. The deliverable branch
was not modified; the review branch was advanced by this addendum only.

VERDICT: ACCEPTED
