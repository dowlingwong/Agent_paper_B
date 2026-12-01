# D.3a a02 terminal-audit admission receipt — independent review

**Unit.** `compute/20261201-01` item 2 — D.3a a02 terminal-audit admission receipt
(`docs/r1/reports/d3a_a02_admission_20261201/`), delivered by task `compute/20261201-01`
item 2 on `origin/coord/coordinator` (`597af69ec`).

**Branch reviewed.** `compute-20261201-01-d3a-a02-admission`

**Commit reviewed.** `96f14b4d8e1adfa2c613642f6aefcfb0c1390da2`

**Base commit.** `2365285749674ecb152a1e339e1a6a287b17cea5` (`origin/main`; the unit
commit's sole parent, `96f14b4d8^`).

**Review branch.** `compute-20261201-01-d3a-a02-admission-review`

**Reviewer.** Fresh independent reviewer; did not write the unit. I read the authority
bytes at the reviewed base, inspected the receipt, and recomputed the derived values
that the committed captures allow. I ran no remote job and did not edit the unit's files.

## 1. Branch shape and base

```sh
$ git log --oneline 236528574..96f14b4d8
96f14b4d8 compute/20261201-01: D.3a a02 terminal-audit admission receipt (49/49 seals, 17,368 charged runs, 1,615 failures = 9.29871% < 18.53%)

$ git rev-parse 96f14b4d8^
2365285749674ecb152a1e339e1a6a287b17cea5

$ git diff --name-status 236528574 96f14b4d8
A  docs/r1/reports/d3a_a02_admission_20261201/ADMISSION.json
A  docs/r1/reports/d3a_a02_admission_20261201/COMMANDS.md
A  docs/r1/reports/d3a_a02_admission_20261201/RECORD.md
A  docs/r1/reports/d3a_a02_admission_20261201/SHA256SUMS.txt
A  docs/r1/reports/d3a_a02_admission_20261201/captures/...   # 19 more capture files
# 23 additions in total, all under docs/r1/reports/d3a_a02_admission_20261201/

$ git diff --name-only 236528574 96f14b4d8 -- r1 docs/r1/authorizations docs/r1/runbooks docs/r1/PLAN.md
(empty)
$ git diff --check 236528574 96f14b4d8
(no output)
```

The unit commit touches no `r1/` code, no signed authorization, no runbook, and no
`PLAN.md` row. `origin/main` is at the stated base. The unit branch tip and the reviewed
commit are both `96f14b4d8`.

## 2. `SHA256SUMS.txt` verification

Run in `docs/r1/reports/d3a_a02_admission_20261201/`:

```sh
$ sha256sum -c SHA256SUMS.txt
ADMISSION.json: OK
captures/a02/DRIVER_EXIT: OK
captures/a02/environment_check.json: OK
captures/a02/gpu_after_stop.txt: OK
captures/a02/gpu_binding.json: OK
captures/a02/instance_cap_stop_checks.txt: OK
captures/a02/launch.status: OK
captures/a02/lease_end.txt: OK
captures/a02/PRELAUNCH_CHECKS.txt: OK
captures/a02/run_id_ledger_a02.json: OK
captures/a02/runtime_error_classes.txt: OK
captures/ada_snapshot_20261201.txt: OK
captures/build_admission_stdout.txt: OK
captures/build_admission.py: OK
captures/chunks.tsv: OK
captures/d3a_analysis_stdout.txt: OK
captures/d3a_analysis.py: OK
captures/d3a_failure_analysis_49chunks.json: OK
captures/gates.json: OK
captures/manifest.json: OK
COMMANDS.md: OK
RECORD.md: OK
EXIT=1
sha256sum: captures/a02/driver.log: No such file or directory
sha256sum: captures/a02/guard.log: No such file or directory
sha256sum: captures/a02/status.log: No such file or directory
```

22 of the 25 listed files verify. The three `.log` entries are written into
`SHA256SUMS.txt` but are not in the commit. Set comparison:

```sh
$ comm -23 <(find . -type f ! -name SHA256SUMS.txt | sed 's|^\./||' | sort) \
           <(awk '{print $2}' SHA256SUMS.txt | sort)
(empty)                      # every present file except SHA256SUMS.txt is listed

$ comm -13 <(find . -type f ! -name SHA256SUMS.txt | sed 's|^\./||' | sort) \
           <(awk '{print $2}' SHA256SUMS.txt | sort)
captures/a02/driver.log
captures/a02/guard.log
captures/a02/status.log
```

The manifest is complete for the 22 files that are present, and `SHA256SUMS.txt` itself is
the only present file not listed. It also lists three files that are absent from the
branch. This is finding F1.

## 3. `ADMISSION.json`

```sh
$ sha256sum ADMISSION.json
6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a  ADMISSION.json
$ wc -c ADMISSION.json
7542
```

The file is 7,542 bytes, compact UTF-8 JSON with a trailing newline. Parsed content:

- Top-level keys are exactly `attempt`, `chunks`, `predeclaration_sha256`, `run_id`,
  `schema`, `section_10_verdict`.
- `schema = r1_d3a_audit_admission/v1`; `run_id = d3a-prod-20261128-a`;
  `attempt = a02`; `section_10_verdict = PASS`.
- `predeclaration_sha256 =
  259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`
  (independently hashed from `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md`,
  same value).
- Exactly 49 chunk entries; the key set is exactly the 7 arms × 7 nodes
  (`A0`, `A0R`, `A1`, `A2`, `EGATE`, `FIXR3`, `LADDER` ×
  `digits_mlp`, `openml_breast_w`, `openml_climate`,
  `openml_credit_approval`, `openml_ionosphere`, `openml_sonar`,
  `tabular_mlp`), each named `<ARM>__<node>__r0`.
- Every entry has exactly the three required keys `seal_sha256`, `charged_runs`,
  `worker_failures`; all 49 `seal_sha256` values are distinct 64-hex digests; the counts
  are integers.

## 4. Totals, gate and tables (re-derived from `gates.json` / `ADMISSION.json`)

```sh
$ python3 - <<'PY'
import json
a=json.load(open('ADMISSION.json'))['chunks']
tr=sum(c['charged_runs'] for c in a.values())
tf=sum(c['worker_failures'] for c in a.values())
print(tr, tf, 100*tf/tr)
print(10000*tf, 1853*tr, 10000*tf <= 1853*tr)
PY
17368 1615 9.298710271764165
16150000 32182904 True
```

- 49 / 49 chunks have `chunk_rc = 0` (`gates.json`), and the monitor output has
  `finalized_chunks = 49`, `pending_chunks = 0`.
- 882 campaigns: the monitor's per-chunk `campaigns` field is 18 on all 49 chunks
  (sum 882); the builder's independent `summary.json["worker_runs"]` check passes.
- Charged runs: **17,368**. Charged failures: **1,615** (**1,593** `invalid_config` +
  **22** `runtime_error`). Pooled rate: **9.298710271764165 %**, i.e. **9.29871 %**.
- §10 gate: `10000 × 1615 = 16,150,000 ≤ 1853 × 17,368 = 32,182,904` — PASS. The margin is
  `32,182,904 − 16,150,000 = 16,032,904` in the gate's integer units, or
  **9.23129 percentage points** below 18.53 % (RECORD's "9.23 pp").
- `gates.json` cross-check: all 49 rows have
  `summary_worker_runs == final_w_sum == charged_runs`; all 49 have
  `seal_verified = true`; the `invalid_config + runtime_error` sum equals the
  `ADMISSION.json` `worker_failures` on every chunk; the admission's per-chunk
  `seal_sha256` equals the `gates.json` value on every chunk.

Per-arm and per-node tables re-derived from `ADMISSION.json` match RECORD exactly:

| Arm | Chunks | Runs | Failures | Rate |
|---|---:|---:|---:|---:|
| A0 | 7 | 2,520 | 333 | 13.2143 % |
| A0R | 7 | 2,520 | 364 | 14.4444 % |
| A1 | 7 | 2,520 | 330 | 13.0952 % |
| A2 | 7 | 2,500 | 345 | 13.8000 % |
| EGATE | 7 | 2,520 | 0 | 0.0000 % |
| FIXR3 | 7 | 2,268 | 0 | 0.0000 % |
| LADDER | 7 | 2,520 | 243 | 9.6429 % |

| Node | Chunks | Runs | Failures | Rate |
|---|---:|---:|---:|---:|
| digits_mlp | 7 | 2,484 | 0 | 0.0000 % |
| openml_breast_w | 7 | 2,484 | 439 | 17.6731 % |
| openml_climate | 7 | 2,480 | 298 | 12.0161 % |
| openml_credit_approval | 7 | 2,484 | 350 | 14.0902 % |
| openml_ionosphere | 7 | 2,484 | 283 | 11.3929 % |
| openml_sonar | 7 | 2,484 | 245 | 9.8631 % |
| tabular_mlp | 7 | 2,468 | 0 | 0.0000 % |

The sums reconcile to 17,368 runs and 1,615 failures. The 22 `runtime_error` records are
all the pre-admitted truncated-mapping YAML `ParserError` (`runtime_error_classes.txt`
has `n 22` and 22 matching lines). The monitor's `proposal_precondition_failed` sum is
172, matching RECORD; its `other_failed` sum is 1,165 (the control-plane skips outside
the charged denominator); its `replicate_records` sum is 4,788, and every EGATE/FIXR3
chunk has zero charged failures, so the replicate contribution is zero.

## 5. Authority and monitor bytes

```sh
$ sha256sum docs/r1/authorizations/d3a_audit_20261130.md
8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7  docs/r1/authorizations/d3a_audit_20261130.md
$ sha256sum docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af  docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
$ sha256sum docs/r1/reports/d3a_audit_window_20261130/captures/d3a_analysis.py
426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f  docs/r1/reports/d3a_audit_window_20261130/captures/d3a_analysis.py
$ sha256sum docs/r1/reports/d3a_a02_admission_20261201/captures/d3a_analysis.py
426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f  docs/r1/reports/d3a_a02_admission_20261201/captures/d3a_analysis.py
```

The signed addendum digest is the `8e4d206a…` value the task and PLAN row cite; the
predeclaration digest is the frozen `25960536…`; the receipt's monitor is byte-identical
to the reviewed `compute/20261130-09` monitor. The `gates.json` values
`analysis_script_sha256 = 426d7fc0…` and `analysis_json_sha256 = 00708441…` match the
committed files and the final `analysis_json_sha256`.

## 6. `RECORD.md` hash table re-check

All 16 RECORD-listed files that are present in the branch hash to the listed value:

| File | Independently recomputed |
|---|---|
| `ADMISSION.json` | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` |
| `captures/gates.json` | `b6a1c9fd3d5e619328ff615106abc6413d00761ffb1290b5e2a173be9d579e3e` |
| `captures/d3a_analysis.py` | `426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f` |
| `captures/d3a_failure_analysis_49chunks.json` | `007084414d3de7d302f13649c0c30a211c37cf1944274fcf6e5959e49078accc` |
| `captures/chunks.tsv` | `2114b8817cc5757e7ad5acedfd58adb9646b93e34f0a56bebb3601c8f0d1b2f4` |
| `captures/manifest.json` | `2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577` |
| `captures/build_admission.py` | `7976b8edaaea4eda11fbbf60bf92da8a5f4100cfe287568c83d413e77326787b` |
| `captures/a02/launch.status` | `0405a6e6bfb6a5e60c0df4d5cf48215fe041718f319975270074ca089fb904a1` |
| `captures/a02/lease_end.txt` | `8b2f53ab139835328aa76ff31e2d10e1359affcba3400a065fc85e0c593edcb2` |
| `captures/a02/environment_check.json` | `303a54776a4cd7d8f2b6c34fad9ec984f94da9eba6436753e066c6ba34125b9c` |
| `captures/a02/gpu_binding.json` | `a831ac66619d11602abfd6a8f8bce6971ff3cecaa95965f466bf7741e7f81453` |
| `captures/a02/run_id_ledger_a02.json` | `4794f31c0c29fb645266de894d7f45a72c73c1a7fb4d178a52d928fed28b3e4d` |
| `captures/a02/PRELAUNCH_CHECKS.txt` | `a0c33a43b7254fd2442310f624045489420eee74942ae1134316d7831a5d604a` |
| `captures/a02/instance_cap_stop_checks.txt` | `1a6fc9dafc3f7319680b2f6e6e0ca75bff519a264f9063999cdc9a5ff07bbe79` |
| `captures/a02/runtime_error_classes.txt` | `6168b816e7bb418c9dc065cb073bdc1d2747f7456cb2a035d158801b18f6ff34` |
| `captures/ada_snapshot_20261201.txt` | `c733f7c534c219738be0d77869f9e471244206208a61f0e729f80d249c5bcd24` |

The three remaining RECORD hashes (`driver.log`, `status.log`, `guard.log`) are the
absent files of F1. In the author's worktree
(`.worktrees/a02-admission-20261201/.../captures/a02/`) the ignored files exist and
recompute to the listed values: `driver.log` and `status.log` are byte-identical
(`072431b8…`) and `guard.log` is `f802166a…`. That worktree copy's driver log has
`chunk_rc=0 tag=01…49` in order, no `stop` line, and the final `leases_released` line.
Those facts are therefore real, but they are not in the reviewed commit.

## 7. Builder and metadata-only inspection

`captures/build_admission.py` was inspected (it cannot run here because its inputs are
the Ada paths `/data1/zli538/…`). It reads:

- `launch.status`, `DRIVER_EXIT`, `status.log`, `lease_end.txt`;
- `chunks.tsv`, the monitored `d3a_failure_analysis_49chunks.json`;
- each chunk's `SHA256SUMS`, `summary.json`, `chunk.json`, and
  `campaigns/*/snapshots/final.json` (`w` only); `retry_ledger.json` is read only to hash
  it;
- it writes only `ADMISSION.json` and `captures/gates.json` under
  `work/d3a_admission_20261201/`.

It uses `charged_runs = Σ final["w"]` and cross-checks against
`summary.json["worker_runs"]`; it checks 49 seals, the 7×7 roster, `W=20`, `llm_cap=80`,
18 instances, proposer/model checks, a single GPU model/uuid, and the exact integer
§10 gate `10000 * total_failures <= 1853 * total_runs`. It does not read labels,
evaluation values, `parsed_metrics`, or metric outcomes. The reviewed monitor
(`d3a_analysis.py`, `426d7fc0…`) reads `summary.json`, `runs.jsonl` and `driver.log` and
uses only run identity, `execution_status`, `failure_category`, budget/role/step keys and
`success`; it does not read or record labels or evaluation values. This supports the
"metadata only / no test or evaluation read" claim by code inspection, though the
campaign code itself at `421559da` was not re-audited here.

The second-run byte-identity claim is **attested**, not independently captured: the only
builder output in the receipt is `build_admission_stdout.txt` (one run). The code's
`json.dumps(..., sort_keys=True, separators=(",", ":"))` plus a timestamp-free
`ADMISSION.json` makes byte-identical output the expected result on unchanged inputs, but
there is no captured second-run `cmp`/digest pair. This is finding F2.

## 8. Runbook admission checklist

| Requirement | Evidence | Result |
|---|---|---|
| Receipt outside `runs/` and driver capture dirs | `docs/r1/reports/d3a_a02_admission_20261201/` | Pass |
| Exact 49 original chunk seals | 49 entries, 49 distinct 64-hex values; builder verifies each seal; `gates.json` `seal_verified=true` 49/49 | Pass, attested on Ada (seal bytes not in the branch) |
| Charged counts from admitted records (`final["w"]`) | builder lines 130–141; 49/49 `summary_worker_runs == final_w_sum == charged_runs`; monitor `charged_runs` matches on all 49 | Pass |
| One GPU model / instance | `gates.json` unique model `NVIDIA RTX 6000 Ada Generation`, unique uuid `GPU-3719bd35-06de-4674-7c7a-e56136fed589`; `gpu_binding.json` card 7 lease | Pass |
| Driver exit | `DRIVER_EXIT = 0`; `launch.status driver_rc=0`; 49/49 `chunk_rc=0` | Pass |
| Lease release | `lease_end.txt ended_utc=2026-11-30T22:11:33Z`; author-worktree `driver.log` ends `leases_released`; `ada_snapshot` shows no D.3a process | Pass, with F1 caveat that the driver log is not committed |
| Pre-admitted runtime-error class only | 22/22 `ParserError: while parsing a flow mapping`; no other class | Pass |
| No test/eval read | builder and monitor access only metadata fields; attested for the campaign code | Pass by inspection / attested |
| `ADMISSION_SHA` | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` | Recorded |

## 9. Cross-check of RECORD times, names and counts

- Launch start `2026-11-29T18:29:38Z`, end `2026-11-30T22:11:33Z`, driver rc 0:
  `launch.status`, `gates.json`, `lease_end.txt` agree.
- First driver chunk start `2026-11-29T18:29:46Z`; last chunk end
  `2026-11-30T22:11:29Z`; driver `leases_released` at `22:11:33Z` (author-worktree
  `driver.log`). Consistent.
- All 49 names in `chunks.tsv` are exactly the admission roster; no duplicate or missing
  name; the monitor's `by_chunk` roster is the same 49 names.
- `gates.json` 49 per-chunk rows all have `chunk_rc=0`, `seal_verified=true`, the same
  `charged_runs`/`worker_failures` as `ADMISSION.json`, and a single GPU model/uuid.
- Per-arm and per-node tables, totals, the 1,593 + 22 split, the 172 prechecks, the 1,165
  `other_failed` records and the 4,788 replicate records all reconcile to the committed
  JSON. No numeric or name inconsistency found.

The only RECORD/JSON inconsistency is the `SHA256SUMS.txt`/log issue: RECORD line 149
says "`SHA256SUMS.txt` covers every file in this directory except itself", which is true
for the 22 present files, but the manifest additionally lists three files that are not in
the directory. That is F1.

## Findings

**F1 — three manifest entries are not in the commit (minor, non-blocking for the
admission conclusion; must be fixed before the receipt is a self-contained record).**
`SHA256SUMS.txt` lists `captures/a02/driver.log`, `captures/a02/guard.log` and
`captures/a02/status.log`; none is tracked in `96f14b4d8`, because the repository's
`*.log` ignore rule excludes them. Consequently `sha256sum -c SHA256SUMS.txt` exits 1 in
a fresh checkout of the branch, and `COMMANDS.md` step 7's `shasum -a 256 -c
SHA256SUMS.txt` cannot be reproduced from the delivered tree. The same files exist
untracked in the author's worktree with exactly the listed hashes, so this is a
packaging/commit problem, not a corrupted manifest: `driver.log`/`status.log` are
`072431b8…` (byte-identical, with 49 ordered `chunk_rc=0` lines and `leases_released`)
and `guard.log` is `f802166a…`. The admission values, `ADMISSION.json` digest and all 22
present files are unaffected. Fix: force-add the three logs in a follow-up commit (do
not amend the reviewed unit commit) or, if they are intentionally not part of the
record, remove them from `SHA256SUMS.txt` and the RECORD/COMMANDS text; then re-run
`sha256sum -c`. The RECORD sentence at line 149 should also be reworded to distinguish
"all present files are covered" from "the manifest has entries for three files not
shipped".

**F2 — the second-run byte-identity claim is attested, not evidenced (minor,
non-blocking).** `RECORD.md` line 37 and `COMMANDS.md` step 3 claim a second full builder
run is byte-identical, but the receipt contains only one builder stdout and no captured
second receipt copy, `cmp` output or second `sha256sum`. The builder's serialization is
deterministic by inspection (`sort_keys=True`, fixed separators, no timestamp in
`ADMISSION.json`), so the claim is plausible; capturing the second run would make it
independently checkable. This does not change any admission number.

## Limits of this review

- The 49 original chunk `SHA256SUMS` bytes and the campaign trees are on Ada, not in the
  branch. I could not re-run the 49 seal checks or the exact-seed roster check from the
  committed captures; I checked the builder logic, the 49 distinct seal digests, the
  49/49 `seal_verified` flags and the summarized `instance_cap_stop_checks.txt`
  (`chunks_checked=49 problems=0`). These are attested on Ada.
- The "no test/evaluation read" property is a property of the campaign code at
  `421559da`, which this review did not re-audit; I inspected the receipt builder and the
  reviewed monitor and found no label or evaluation-value access in either.
- The missing logs were inspected in the author's worktree only to establish that the
  manifest entries are genuine; the reviewed artifact is the commit, and F1 stands
  because the commit does not contain them.

FINAL VERDICT: ACCEPTED WITH MINORS

## Re-check at 3a1fc7f5d

Re-checked the advanced unit tip `3a1fc7f5df7983e74b7388c96eef760b5dfcab4c`
(`compute-20261201-01-d3a-a02-admission`). The new commit force-adds exactly the three
files F1 named and changes nothing else:

```sh
$ git diff --name-status 96f14b4d8 3a1fc7f5d
A  docs/r1/reports/d3a_a02_admission_20261201/captures/a02/driver.log
A  docs/r1/reports/d3a_a02_admission_20261201/captures/a02/guard.log
A  docs/r1/reports/d3a_a02_admission_20261201/captures/a02/status.log
```

The three blobs recompute to the values already in `SHA256SUMS.txt`:
`driver.log` = `072431b8e1ce20cc793f16c3ef2ae5d307185abd89e7b48f2e63d33a0823d6ec`,
`status.log` = the same digest (the driver writes both bytes-identically), and
`guard.log` = `f802166aea6795fb10912f029966548c1d9070062255914dc181d4c615abb5ee`.
`ADMISSION.json` is unchanged at
`6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a`, and
`SHA256SUMS.txt` is unchanged at
`6cb3a7ae2705cb9b478fae0590ab8eb3e499669e41bc3dddca138511c310ef0e`.

In the new tree, `sha256sum -c SHA256SUMS.txt` exits **0** with all **25/25** listed
files `OK` (including the three logs). F1 is fixed. F2 remains as documented in the
original review: the second-run byte-identity is attested, not captured, and the builder
is deterministic by inspection; it is a non-blocking minor.

FINAL VERDICT: ACCEPTED WITH MINORS @ 3a1fc7f5d
