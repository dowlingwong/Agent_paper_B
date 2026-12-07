# Independent tier-E review — Kev-4B one-step decision value (Sweep 2 dev)

- Task `compute/20261207-02`, candidate `58232af115655d9853a0c650184559466ee2f11e`, base `b487eccc1a057582ff0f87778def767d66b80dbd`.
- The run used reviewed executable `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f`; `r1/c3/train/kev_decision_value.py` has sha256 `991df8ddc48ca0375fcab4f16d6cbe15de24315228386a56b503280fdc85a310` at the delivery commit, at the base, and in this candidate (the candidate is docs-only).
- Fresh reviewer, independent of the author. I did not modify the target. Remote access was read-only; I opened no test/evaluation partition, audit tree, or label block and copied no data off the host.
- Scope of the candidate: `git diff --stat b487eccc1..58232af11` shows seven added files and 373 insertions, all under `docs/r1/reports/kev_decision_value_20261207/`. `git diff --check b487eccc1..58232af11` is clean. No executable, test, pin, config, roster, or release file is changed.

## 1. Manifest and aggregate hash

From `docs/r1/reports/kev_decision_value_20261207`:

```text
$ sha256sum -c MANIFEST.sha256
REPORT.md: OK
run-record.json: OK
kev-decision-value.json: OK
run.status: OK
scripts/reconstruct_roster_targets.py: OK
scripts/run_kev_decision_value.sh: OK
sha256sum: run.log: No such file or directory
(exit 1)

$ sha256sum kev-decision-value.json
73638fdf6ad93652ad3189e1c4af044d16c881ba77ffa6a41b780fa4ef5b261d  kev-decision-value.json
```

The required aggregate hash is exactly `73638fdf6ad93652ad3189e1c4af044d16c881ba77ffa6a41b780fa4ef5b261d`. The other observed manifest hashes are `c4962053…` (`REPORT.md`), `632e6fc8…` (`run-record.json`), `418a5c17…` (`run.status`), `90e8fa41…` (reconstruction script), and `19d18b9f…` (run script). `git ls-tree -r --name-only HEAD -- .` lists seven committed files: `MANIFEST.sha256`, `REPORT.md`, `kev-decision-value.json`, `run-record.json`, `run.status`, and the two scripts. **`run.log` is in `MANIFEST.sha256` but is not committed.** Its recorded hash is `586b5ecb…`; the remote log at the recorded path has exactly that hash (section 5), so the omission is a packaging defect, not a corrupted or missing execution trace. This is minor M1.

## 2. Independent aggregate recomputation and report cross-check

I loaded only the committed aggregate JSON and recomputed the directional counts, the both-run count, and the pooled means over all 181 edits (agreements included). Command:

```text
$ python3 - <<'PY'
import json
d=json.load(open('docs/r1/reports/kev_decision_value_20261207/kev-decision-value.json'))
t=d['totals_by_direction']
print('run_flips',t['kev_only_runs']['rows']+t['baseline_only_runs']['rows'])
print('keep_flips',t['kev_only_keeps']['rows']+t['baseline_only_keeps']['rows'])
print('both_run_rows(from groups)',t['agree']['rows']+t['kev_only_keeps']['rows']+t['baseline_only_keeps']['rows'],'json',d['both_run_rows'])
print('total_rows',sum(v['rows'] for v in t.values()))
for col in ('net_runs','retained_gain','net_utility'):
    s=sum(v[col] for v in t.values()); print(col,repr(s),repr(s/181))
PY
run_flips 23
keep_flips 24
both_run_rows(from groups) 158 json 158
total_rows 181
net_runs -21 -0.11602209944751381
retained_gain -8.185245622306395 -0.04522235150445522
net_utility -6.0852456223063935 -0.03362014155970383
```

Thus, from the JSON alone: Kev-only runs 1 + baseline-only runs 22 = **23 run flips**; Kev-only keeps 2 + baseline-only keeps 22 = **24 keep flips**; agreements 134 + the 24 both-run flips = **158 both-run rows**; and 134 + 1 + 22 + 2 + 22 = **181 edits**. The pooled means are net runs `−0.11602209944751381`, retained gain `−0.04522235150445522`, and net utility `−0.03362014155970383`, matching the JSON estimates. The per-direction identity `net_utility = retained_gain − 0.1 × net_runs` holds (largest floating-point residual `4.4e-16`). Equal-task means recomputed as the unweighted mean of the seven task estimates give `−0.09825162606666592`, `−0.04035758029661786`, and `−0.030532417689951262`, matching the JSON.

I then parsed every numeric table cell in `REPORT.md` and compared it to the JSON at six decimal places: the five direction rows, the pooled and equal-task three-column estimates and 95 % bounds, and all seven per-task rows (rows, starts, estimate, and both CI bounds). The comparison script printed:

```text
direction rows parsed: ['agree', 'baseline_only_keeps', 'baseline_only_runs', 'kev_only_keeps', 'kev_only_runs']
REPORT TABLES MATCH JSON (direction, pooled, equal-task, 7 tasks)
```

The report's prose values also reconcile: 23 + 24 = 47 changed decisions; 22 baseline-only runs and 1 Kev-only run give the −21 net and −0.116 mean; the −7.691480 Kev-only candidate gain gives utility −7.791480; the 22 skipped runs give +1.829357 utility against −0.370643 retained gain; the pooled/equal-task utility point estimates and intervals are `−0.033620 [−0.103523, +0.008439]` and `−0.030532 [−0.068312, +0.007456]`; `tabular_mlp` is +0.021217 [+0.016383, +0.026379]. Bootstrap intervals are not independently reconstructible from the aggregate JSON alone; I checked their reported bounds against the JSON rather than recomputing the resampling.

## 3. Privacy and identifier scan

A scan of the committed directory for long hex strings returned only the expected hashes: the roster `dd10715a…`, base `b487eccc…`, output `73638fdf…`, release receipt `de95b218…`, predictions `429bdea0…`, delivery `7b6c4684…`, executable `991df8dd…`, log `586b5ecb…`, the two scripts, the two rebuilt target files, and the record-file hashes. It returned no proposal IDs, instance IDs, start IDs, folded-pair identifiers, token IDs, or per-row label vectors. `proposal_id`, `instance`, `y`, and `delta_label` appear only as field names in the reconstruction script's code; no actual value is printed. The aggregate JSON contains only task-level counts, sums, means, intervals, and the three authority hashes. The report contains aggregate counts/sums/means and hashes only.

The committed host paths are the released train/dev root, the rebuilt roster directory, the Kev prediction file, the scoring output, and the run root. None is a test/evaluation partition, an audit tree, or a `label_block.*` path. The report's mention of `/work/dwong/qwen4_20261206/roster-20261206` is the hand-off path whose absence is recorded below; it is not a live label partition path. The scorer's `_safe_path` refuses test, `val_test`, `audit`, `eval`, sealed, `label_block.*`, and raw-audit-evidence paths, and `load_traindev` requires a receipt with `evaluation_rows == 0`; the remote receipt reports `stage=traindev`, `source=sweep2`, `evaluation_rows=0`. I did not open a test/evaluation partition, audit tree, or label block.

## 4. Authority bindings and frozen scorer

The aggregate JSON declares `roster_sha256=dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b`, `release_sha256=de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c`, and `prediction_sha256=429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded`. The scorer binds them with module constants `ROSTER_SHA`, `KEV_SHA`, and `pilot.SWEEP2_RECEIPT`; the roster manifest is checked by `pilot.captured_bytes`, the predictions by `pilot.read_rows(..., KEV_SHA)`, and the release by `arms_freeze.load_traindev(..., pilot.SWEEP2_RECEIPT)`. Remote `sha256sum` of the three files returned exactly the three declared values (section 5). The executable hash `991df8dd…` is identical at delivery `7b6c4684`, at base `b487eccc`, and at candidate `58232af1`.

`r1/c3/train/kev_decision_value.py` lines 97–100 contain the frozen assertions:

```python
if (result["both_run_rows"] != 158
        or sum(counts[g]["rows"] for g in ("kev_only_runs", "baseline_only_runs")) != 23
        or sum(counts[g]["rows"] for g in ("kev_only_keeps", "baseline_only_keeps")) != 24):
    raise ValueError("decisions differ from the frozen full-roster comparison")
```

The output is opened only after those assertions, with exclusive-create mode `"xb"` (line 101), and `pilot.json_bytes` serialises with sorted keys and `allow_nan=False`. A second run to the same path therefore fails before overwriting. There is no other output write in the scorer. Focused tests on the review machine: `python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_kev_decision_value.py` gave **10 passed in 1.49 s**, consistent with the recorded deepthought run of 10 passed.

## 5. Remote corroboration

Read-only on `deepthought`:

```text
$ ssh deepthought 'sha256sum /ceph/dwong/qwen4_20261206/scoring-out/kev-decision-value-20261207-a1/kev-decision-value.json'
73638fdf6ad93652ad3189e1c4af044d16c881ba77ffa6a41b780fa4ef5b261d  /ceph/dwong/qwen4_20261206/scoring-out/kev-decision-value-20261207-a1/kev-decision-value.json

$ cat …/run-kev-decision-value-20261207/kev-decision-value-20261207-a1.status
EXIT=0
```

The log tail shows `delivery_sha 7b6c4684…`, `checkout_head 7b6c4684…`, `origin_main b487eccc…`, `roster_manifest_sha256 dd10715a…`, `kev_dev_sha256 429bdea0…`, `release_receipt_sha256 de95b218…`, `python 3.12.2 1.26.4`, `score_rc 0`, `output_sha256 73638fdf…`, and `output_bytes 3118`. The remote log's own hash is `586b5ecbbb32052d46f102f87e2176167fdd881990e159713dfd3f9ce4ae18ef`, matching the `run.log` entry in `MANIFEST.sha256` and in `run-record.json`; the file is simply not committed. The three authority files independently hash to the declared values:

```text
dd10715a…  .../roster-decision-20261207/manifest.json
de95b218…  .../release_sweep2_traindev_v2/sweep2/traindev/RECEIPT.json
429bdea0…  .../scoring-inputs/pred-kev-4b-dev.jsonl
```

The exact hand-off path `/work/dwong/qwen4_20261206/roster-20261206` does not exist on the host (`test -e` returned absent; neither the directory nor its manifest is present). No host files were written.

## 6. Roster reconstruction assessment

The report says the frozen roster manifest `dd10715a…` binds two label-bearing target files that no longer existed on the data host, and that it rebuilt them from the released train/dev partition, audited proposal table and pinned P3 split, then checked them against the frozen manifest. The committed `scripts/reconstruct_roster_targets.py` (sha256 `90e8fa41…`) does exactly that: it loads the frozen manifest, verifies the release receipt, loads the receipt-bound release labels and proposal table, loads the pinned P3 assignment, rebuilds the train/dev targets through `arms_freeze.training_rows`, and hard-fails unless each rebuilt target matches the manifest's `files` hash and the copied manifest matches `dd10715a…`. It also copies and rechecks `train.inputs.jsonl` and `dev.inputs.jsonl` against the frozen manifest. On the host, the rebuilt manifest is byte-identical to `dd10715a…` and its `files` entries for `train.targets.jsonl` and `dev.targets.jsonl` are `eaa243ce…` and `2c68f5a2…`, with 757/181 rows and 21 dev starts. The scorer independently rechecks the manifest and both target hashes before scoring, and it exited 0.

This is an acceptable engineering recovery, not a material deviation requiring a STOP or author decision. The byte-identical manifest and target hashes mean the scoring inputs are the frozen inputs, not a new or re-selected population; the rebuilding path is authority-bound by the receipt, proposal-table hash and pinned split; and the scorer's own hash checks would have refused any mismatch. The vanished `/work/dwong/qwen4_20261206/roster-20261206` path should remain recorded as the reason the files were rebuilt (it is recorded in `REPORT.md` and `run-record.json`), but it does not change the scored data.

## Minors

- **M1 (packaging/documentation, non-blocking).** `run.log` is absent from the candidate commit even though it is listed in `MANIFEST.sha256`, captured in `run-record.json` (`586b5ecb…`), and described in `REPORT.md` as "run log and status committed beside it." `sha256sum -c MANIFEST.sha256` therefore fails on that one entry. The remote log exists and its hash matches the recorded value, so the execution trace is authentic and traceable; the defect is that the committed record is incomplete and the report's sentence is inaccurate. A follow-up should commit the log (or remove the manifest entry and correct the sentence). This does not affect any numeric value, the authority bindings, or privacy.

No material numeric or privacy defect was found. The committed aggregate is internally consistent, the reported tables match it, the authority bindings are confirmed on the host, and the reconstruction is hash-verified.

## Delta recheck (delivery tip `81ffa59a`)

- `git diff --stat 58232af1..81ffa59a` is docs-only: `MANIFEST.sha256`, `REPORT.md` (Independent review section only), added `run.log`, and the unchanged review record; the aggregate JSON remains `73638fdf…`.
- Extracted the tip with `git archive 81ffa59a docs/r1/reports/kev_decision_value_20261207 | tar -x -C "$tmp"` and ran `sha256sum -c MANIFEST.sha256`: all seven entries are `OK`, including `run.log` (`586b5ecb…`).
- Review-record blob `303a8ac8…` is identical at `35b6e01d` and `81ffa59a`; M1 is closed.

FINAL VERDICT: ACCEPTED @ 58232af115655d9853a0c650184559466ee2f11e
