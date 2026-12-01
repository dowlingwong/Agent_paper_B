# D.3a G7 outcome table — independent review (`compute/20261201-03` step 1)

**Reviewer.** Fresh independent reviewer (`g7-reviewer`); I did not write the unit under review.
**Branch reviewed.** `compute-20261201-03-d3a-g7`, tip `c558a8fd8c63d79fca438f869e1a40f5ed3d06f1`.
**Base.** `a72b3026afb46ddd577f9156c9555edf5e13ebb8` (`origin/main`); the unit is one commit on top of it.
**Review branch.** `compute-20261201-03-d3a-g7-review`, created from `c558a8fd8`; it adds only this file.
**Date.** 1 Dec 2026.

**Transcript conventions.** Commands were run from the worktree root unless a `cd` is shown. In the
long transcripts, `/…/` abbreviates the absolute worktree paths
(`/Users/wongdowling/Documents/agent_paper_B-workers/compute/.worktrees/g7-verify-421559da` and
`…/g7-review-20261201`), and `…` abbreviates an unchanged argument or a long line I have elided.
The table-hash and pinned-`validate_table` commands are given with their full paths in V2/V5.

## Verdict summary

The table itself is sound. It has the exact `r1_d3_outcome/v2` header, 882 rows covering the declared
7 arms × 7 nodes × 18 instance seeds × repetition 0 design, and it passes both the pinned
`D3.validate_table(t, "D.3a")` and a separate, full §8 schema check written for this review. Its
`sigma_node` is exactly the pinned noise table, its `predeclaration_sha256` is exactly the frozen
revision 7 file, its serialization is byte-identical to the pinned builder's `write_table`, and its
aggregate counts reconcile exactly to the accepted terminal-audit seal (`Y_final` 882, `Y_keep` 3,656,
`Y_w` 3,528, `g7_rows` 7,934) and to the admission receipt (49 chunks, 17,368 charged runs, 1,615
failures = 9.29871 %). The `analyse` subcommand was not run and no analysis output exists in the branch.

It is nevertheless **not accepted as committed**, because the unit's own seal cannot be verified:
`SHA256SUMS` names a `build.log` that is not in the commit (it is excluded by `.gitignore`'s `*.log`),
so `sha256sum -c SHA256SUMS` exits 1 and `RECORD.md:64`'s "8/8 OK" is false for the committed artifact
set. This is the same failure mode as F1 of the terminal-audit review (blocking until `watch.log` was force-added). It is packaging-only
and cheap to fix, but it blocks the seal claim.

| Finding | Severity | Location | Issue | Proposed fix |
|---|---|---|---|---|
| **F1** | **Blocking** | `docs/r1/reports/d3a_g7_20261201/SHA256SUMS:4`; `RECORD.md:64` | `SHA256SUMS` lists `build.log` (sha256 `17b532cd…`), but `build.log` is not committed (ignored by `.gitignore:3:*.log`); `sha256sum -c` exits 1 with "build.log: No such file or directory", and "8/8 OK" is false. | Force-add the exact `build.log` bytes (reconstruction below hashes to the listed digest; label it reconstructed) and keep the entry, **or** delete the `build.log` line from `SHA256SUMS` and correct `RECORD.md` to "7/7 OK". Re-run `sha256sum -c` and capture the run. |
| **F2** | Minor | `docs/r1/reports/d3a_g7_20261201/COMMAND.txt:1` | Trailing space at end of line 1; `git diff --check a72b3026 c558a8fd8` exits 2. | Strip the trailing space (it was introduced by the shell redirect). |
| **F3** | Minor | `docs/r1/reports/d3a_g7_20261201/STEP2_ANALYSIS.json` | The step-2 record has `cwd`/`pythonpath` containing `paper-g7-421559da`, but no explicit full `code_commit` field. The task requires the commit recorded in this file. | Add `"code_commit": "421559da246170f3dcc53a815f5151b58821d6fb"` (optionally the three source sha256s already in `ENVIRONMENT.txt`). |
| **F4** | Minor | `docs/r1/reports/d3a_g7_20261201/RECORD.md:74` | "The builder's D.3b-only `--check-fallbacks` path … was not run" misdescribes the pinned builder: `--check-fallbacks` does not exist at `421559da`; it was added later at `main` (`d667fc345`, 30 Nov) and is D.3b-only. | Reword: the pinned `421559da` builder offers no `--check-fallbacks`; the main-only D.3b path is not applicable to D.3a. |
| **F5** | Minor | `SEAL.json:11`; `RECORD.md:26,29`; `r1/c3/d3/assemble.py` `load_audits` | The raw inputs (`g7_rows.jsonl`, the 49 chunks' `summary.json`) are not committed and no hash-verification capture is committed; the builder's `load_audits` reads `g7_rows.jsonl` without checking its digest. The digest chain is documented but not re-runnable from the repository. | Commit a short input-digest capture (or make the builder hash `g7_rows.jsonl` and record the check), so the SEAL's `input.audit_g7_rows_sha256` is verified at build time by an artifact, not only by prose. |

## Verification detail

### V1 — branch shape and scope: PASS except whitespace

```text
$ git rev-list --parents -n 1 c558a8fd8
c558a8fd8c63d79fca438f869e1a40f5ed3d06f1 a72b3026afb46ddd577f9156c9555edf5e13ebb8
$ git rev-list --count a72b3026..c558a8fd8
1
$ git diff --name-only a72b3026 c558a8fd8
docs/r1/reports/d3a_g7_20261201/COMMAND.txt
docs/r1/reports/d3a_g7_20261201/ENVIRONMENT.txt
docs/r1/reports/d3a_g7_20261201/RECORD.md
docs/r1/reports/d3a_g7_20261201/SEAL.json
docs/r1/reports/d3a_g7_20261201/SHA256SUMS
docs/r1/reports/d3a_g7_20261201/STEP2_ANALYSIS.json
docs/r1/reports/d3a_g7_20261201/VALIDATION.txt
docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json
docs/r1/reports/d3a_g7_20261201/validate_g7.py
$ git rev-parse origin/main a72b3026
a72b3026afb46ddd577f9156c9555edf5e13ebb8
a72b3026afb46ddd577f9156c9555edf5e13ebb8
```

One unit commit, sole parent `a72b3026`, and every changed path is under
`docs/r1/reports/d3a_g7_20261201/`: no `r1/` code, no signed authorization, no `PLAN`/runbook change.
`git diff --check` is **not** clean:

```text
$ git diff --check a72b3026 c558a8fd8
docs/r1/reports/d3a_g7_20261201/COMMAND.txt:1: trailing whitespace.
+/data1/zli538/paperb_d3a_20261129/venv/bin/python -m r1.c3.d3.assemble … --out /data1/zli538/paperb_d3a_20261201/g7_outcome_20261201/r1_d3_outcome_v2.json
$ echo $?
2
```

One trailing space, `COMMAND.txt:1` (F2).

### V2 — seal and table bytes: table PASS, manifest FAIL

```text
$ cd docs/r1/reports/d3a_g7_20261201
$ sha256sum -c SHA256SUMS
r1_d3_outcome_v2.json: OK
COMMAND.txt: OK
ENVIRONMENT.txt: OK
VALIDATION.txt: OK
validate_g7.py: OK
SEAL.json: OK
STEP2_ANALYSIS.json: OK
sha256sum: build.log: No such file or directory
$ echo $?
1
```

The committed table verifies exactly:

```text
$ sha256sum r1_d3_outcome_v2.json
85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0  r1_d3_outcome_v2.json
$ git cat-file blob HEAD:docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json | sha256sum
85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0  -
$ wc -c < r1_d3_outcome_v2.json
1199818
$ python3 -c 'import json;json.load(open("r1_d3_outcome_v2.json"));print("JSON_OK")'
JSON_OK
```

1,199,818 bytes is well under the 64 MiB limit. The manifest failure is F1. The missing `build.log`
bytes are recoverable and hash to the entry, which makes this a packaging fix rather than a data loss:

```text
$ python3 - <<'EOF'
import json, hashlib
out = "/data1/zli538/paperb_d3a_20261201/g7_outcome_20261201/r1_d3_outcome_v2.json"
b = (json.dumps({"out": out, "rows": 882, "stage": "D.3a"}, sort_keys=True) + "\n").encode()
print(hashlib.sha256(b).hexdigest())
EOF
17b532cdb64ffd0add86f857803c0fcd160346006706520784ee417dc2f0226a
```

That is exactly `SHA256SUMS:4` (`17b532cd…  build.log`). `build.log` is ignored because of
`.gitignore:3:*.log` (`git check-ignore -v docs/r1/reports/d3a_g7_20261201/build.log` →
`.gitignore:3:*.log`), and no commit on any ref contains it.

### V3 — header: PASS

```text
schema                 r1_d3_outcome/v2
stage                  D.3a
predeclaration_sha256  259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
noise_source_sha256    3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310
arms                   ["A0","A0R","A1","A2","FIXR3","EGATE","LADDER"]
a6_entered             null
repetitions            1
```

`arms` is exactly the seven D.3a arms in the declared order; `a6_entered` is null; `repetitions` is 1.
The header value is the digest of the frozen rev 7 pre-declaration file, not merely a string: the frozen rev 7 file at
`origin/main` and at `421559da` hashes to `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`.
The noise source is the file at `results/r1/noise/D28_REPAIR_20261027/summary.json`:

```text
$ shasum -a 256 results/r1/noise/D28_REPAIR_20261027/summary.json
3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310  results/r1/noise/D28_REPAIR_20261027/summary.json
```

`sigma_node` has exactly the seven node keys, all positive and finite, and equals the pinned noise
table. I recomputed `dataset.noise_table`'s rule (median `sd_joint` over material edits) independently
from the summary, and also ran the pinned verifier:

```text
$ PYTHONPATH=/…/.worktrees/g7-verify-421559da /…/.venv/bin/python - <<'EOF'  # pinned D3.validate_table + verify_sigma…
validate_table OK
verify_sigma_against_noise_source OK
digits_mlp             0.006613322803772441 == 0.006613322803772441
openml_breast_w        0.006242116126275927 == 0.006242116126275927
openml_climate         0.005471612522515804 == 0.005471612522515804
openml_credit_approval 0.014616679475904568 == 0.014616679475904568
openml_ionosphere      0.042374963971105996 == 0.042374963971105996
openml_sonar           0.046392368714306215 == 0.046392368714306215
tabular_mlp            0.0035613789827285583 == 0.0035613789827285583
```

### V4 — full §8 schema, independently of the builder's `validate_table`: PASS

I wrote a standalone checker (`/tmp/g7_independent_check.py`, no `r1` import) that re-implements the
rev 7 §8 header, row keys, types, ranges, design, uniqueness, `y_raw_w`, `ended_on`, keep/improving,
GPU-model and `infra_attempts` rules. Selected output (long collections elided where marked):

```text
rows 882
start_final rows: 13
start_final (arm,node) counts: A0/breast 2, A0R/breast 2, A1/breast 2, A2/breast 2,
  LADDER/breast 2, A0/sonar 1, A0R/sonar 1, LADDER/sonar 1
start_final y_raw values: {0.0}
ended_on: {'worker_runs': 751, 'llm_call_cap': 5, 'no_fundable_candidate': 126}
per arm: {'A0': 126, 'A0R': 126, 'A1': 126, 'A2': 126, 'FIXR3': 126, 'EGATE': 126, 'LADDER': 126}
per node: {… each 126 …}
per arm-node cells: 49
gpu models: {'NVIDIA RTX 6000 Ada Generation'}
keeps==0 rows: 0   last_keep null: 0   last_improving null: 132
worker_runs distribution: {12: 1, 16: 2, 18: 128, 20: 751}
infra_attempts distribution: {1: 882}
failures: []
PASS
```

Specifically, the checker confirmed: exactly the 9 §8 header keys and the 34 §8 row keys (no extra or
missing); 882 unique `(arm,node,instance_seed,repetition)` keys; the design is exactly
7 arms × 7 nodes × seeds 6201–6218 × repetition 0; every `status` is `complete`; every `y_raw` is
finite; `y_raw_w` has exactly keys `5/10/15/20`, is null iff `worker_runs < w`, and `y_raw_w["20"]`
equals `y_raw` on all 751 rows at 20 runs; `ended_on` is consistent (`worker_runs` iff 20 runs,
`llm_call_cap` only at 80 calls, `no_fundable_candidate` only for FIXR3/EGATE below the cap);
`last_keep_run` is null iff `keeps == 0` and lies in `1..worker_runs`, `last_improving_run` lies in
`1..last_keep_run`; `gpu_model` is the same non-empty 30-character string for every arm of every
instance; `infra_attempts` is 1 everywhere; `keeps`/`distinct_configs_executed` never exceed
`worker_runs`; `duplicates_executed ≤ duplicates_proposed ≤ proposals = llm_calls`; `rule_skips` is
zero outside the rule-layer arms and `value_skips` zero outside the screen arms; start configurations
are one per node and audit seeds are exactly `6700 + 10i + k`.

Two extra strong checks:

- The file is **byte-identical** to the pinned writer's serialization
  `json.dumps(table, indent=1, sort_keys=True) + "\n"` (1,199,818 bytes; same sha256), and the rows are
  in the pinned builder's arm/node/seed/rep order. This is what `421559da`'s `write_table` emits.
- The `y_raw` distribution is plausible: min `-0.0957983`, max `0.0882354`, median `0.0005233`;
  `Y = y_raw/sigma_node` ranges `-4.66..5.50`; paired arms share `y_raw` on an instance as expected
  from the audit cache.

### V5 — pinned-code `D3.validate_table`: PASS

I did not use the branch's or `main`'s analysis code. I created a scratch worktree at the pinned
commit:

```text
$ git worktree add /Users/wongdowling/Documents/agent_paper_B-workers/compute/.worktrees/g7-verify-421559da 421559da
HEAD is now at 421559da2 Merge compute-eint-dev-census-20261129 (bf520e83)…
```

Source hashes at `421559da` match the record exactly:

```text
r1/c3/d3_analysis.py       e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb
r1/c3/d3_outcome_table.py  a87343a6c6665432aec5ea8a669e01b8c7ae00d0a7b7d6e72d1b6c88e3225df4
r1/c3/d3/assemble.py       58a64f787d19462d69d0d47b136e172ecde8aa5bba99e41ff2f8bb2efccbe646
```

At `origin/main`, `assemble.py` is `b8fe95d9d92c63950ca9fe2a60c6c2dc9d5ce81eed958adf352d11fe77ff3e8c`,
so the record's statement that it differs at `main` is true. I ran the committed `validate_g7.py`
with `PYTHONPATH` pointing at the pinned checkout (and verified `D3.__file__` resolved to
`…/g7-verify-421559da/r1/c3/d3_analysis.py`):

Selected lines (long collections elided):

```text
$ cd /tmp && PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/compute/.worktrees/g7-verify-421559da \
    /Users/wongdowling/Documents/agent_paper_B-workers/compute/.venv/bin/python \
    /Users/wongdowling/Documents/agent_paper_B-workers/compute/.worktrees/g7-review-20261201/docs/r1/reports/d3a_g7_20261201/validate_g7.py \
    /Users/wongdowling/Documents/agent_paper_B-workers/compute/.worktrees/g7-review-20261201/docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json
schema r1_d3_outcome/v2
stage D.3a
predeclaration_sha256 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
noise_source_sha256 3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310
arms ['A0', 'A0R', 'A1', 'A2', 'FIXR3', 'EGATE', 'LADDER']
a6_entered None
repetitions 1
rows 882
unique_keys 882
per_arm {'A0': 126, 'A0R': 126, 'A1': 126, 'A2': 126, 'EGATE': 126, 'FIXR3': 126, 'LADDER': 126}
per_node {… each 126 …}
per_arm_node 49
sigma_node {…}
nonfinite_y_raw 0
bad_sigma []
row_keys […34 keys…]
last_keep_null 0
final_eq_start 13
y_raw_zero 13
status_counts {'complete': 882}
ended_on_counts {'llm_call_cap': 5, 'no_fundable_candidate': 126, 'worker_runs': 751}
VALIDATE_OK
```

A direct `D3.validate_table(t, "D.3a")` from the pinned module also returned OK. The re-run output
is byte-identical to the committed `VALIDATION.txt` (`diff -u VALIDATION.txt /tmp/val_out.txt`
reported no differences). **PASS.**

### V6 — step 2 not run: evidence consistent, with two caveats

`STEP2_ANALYSIS.json` says:

```text
"status": "NOT RUN - waits for the coordinator GO in a later card"
"command": "… -m r1.c3.d3_analysis analyse --d3a …/r1_d3_outcome_v2.json \
            --d3b-not-run not_started --predeclaration …/D3_PREDECLARATION_DRAFT_20261129_R7.md \
            --out …/g7_analysis_20261201/d3_analysis_20261201.json"
"interpreter": "/data1/zli538/paperb_d3a_20261129/venv/bin/python (Python 3.11.12)"
"input_table_sha256": "85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0"
"predeclaration_sha256": "259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af"
"output": "/data1/zli538/paperb_d3a_20261201/g7_analysis_20261201/d3_analysis_20261201.json"
```

The table and pre-declaration input digests, the interpreter, the command and the output path are all
recorded. The `code_commit` is **not** an explicit field (F3); it is only implicit in `cwd`/`pythonpath`
as `paper-g7-421559da`.

No analysis output exists on the branch: `git ls-tree -r --name-only c558a8fd8` has no
`d3_analysis_*.json`/`g7_analysis*` file; `git grep` for `p_two_sided|holm|bootstrap|contrast|d3a_family`
under the unit directory returns nothing; the only occurrences of `analyse` in the unit directory are the command recorded
in `STEP2_ANALYSIS.json` and the record's prose. The build command in `COMMAND.txt` is the
`assemble` build, not the analysis. The `d3_analysis` import in the builder/`validate_g7.py` is for
`validate_table` and its constants, not for the `analyse` subcommand.

Caveats. (i) There is no shell capture in the unit, so "not invoked" rests on the absence of an output
file plus the record, not on a transcript. (ii) A read-only SSH check of the recorded output path was
attempted but the reviewer's environment cannot resolve the host:

```text
$ ssh -o BatchMode=yes -o ConnectTimeout=6 ucrtasl 'test -e …/d3_analysis_20261201.json && …'
ssh: Could not resolve hostname ucrtasl: nodename nor servname provided, or not known
```

So the remote absence is not independently confirmed here; the local branch evidence is consistent
with step 2 not having run.

### V7 — the 13 start-final rows and the audit/admission aggregates: PASS

The prior accepted audit-seal record on `origin/main` gives `out/g7_rows.jsonl` sha256
`923e4dcd28b0f2c9374097eb170b8358f454ebc5692a8ca1790f5ce901621b39`, 7,934 lines, `Y_final` 882,
`Y_keep` 3,656, `Y_w` 3,528. The unit's `SEAL.json` cites the same `g7_rows` digest and count, 49
chunks and 882 summaries. The committed admission receipt verifies:

```text
$ shasum -a 256 docs/r1/reports/d3a_a02_admission_20261201/ADMISSION.json
6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a  docs/r1/reports/d3a_a02_admission_20261201/ADMISSION.json
49 chunks; Σ charged_runs = 17,368; Σ worker_failures = 1,615; 1615/17368 = 9.298710… %
```

The table reconciles to those aggregates **exactly**, which is strong evidence it was built from the
sealed audit, not hand-edited:

- 13 `final_config_hash == start_config_hash` rows, all `y_raw = 0.0`, all `ended_on = worker_runs`:
  10 `openml_breast_w`, 3 `openml_sonar` — exactly the audit record's 13 (869 audited + 13 by rule =
  882).
- Σ `keeps` = **3,656**, exactly the audit's `Y_keep` count.
- Non-null `y_raw_w` points = 3,528 − 132 = 3,396 (132 missing-w points, from the 130 rows at
  <20 runs with one null plus the one 12-run row with two nulls); 882 final + 3,656 keep + 3,396 w =
  **7,934**, exactly `g7_rows`. This also independently explains the 7,934 count.
- Per-arm Σ `worker_runs` equals the admission's per-arm charged runs: A0 2,520; A0R 2,520; A1 2,520;
  A2 2,500; FIXR3 2,268; EGATE 2,520; LADDER 2,520; total **17,368**.
- Per-node Σ `worker_runs` equals the admission's per-node charged runs (2,484 / 2,484 / 2,480 /
  2,484 / 2,484 / 2,484 / 2,468).

On the 13-row explanation: the record says they are start-final because an earlier keep was demoted
at the end. The table's own snapshot pattern supports this: 12 of the 13 have `y_raw_w = 0.0` at all of
5/10/15/20 (the demotion happened by the last keep at run 3–4), and the one exception, LADDER
`openml_sonar` s6218, has non-zero `Y(5)/Y(10)/Y(15)` and `y_raw_w["20"] = 0` with `last_keep_run = 20`
(the demotion is the last keep). `last_keep_run` is non-null on all 13. This is internally consistent.
The record's "consistent with the admitted 9.29871 % charged-failure rate" is a plausibility statement,
not a derived test; directionally it holds (all 13 are on `openml_breast_w`/`openml_sonar`, and none
are on the two zero-failure nodes `digits_mlp`/`tabular_mlp`). The keep audits themselves are not
committed, so the demotion history cannot be independently re-audited from the repository (part of F5).

One cross-record wording point, not a unit defect: the admission record says "A2 has two campaigns
that ended early (20 fewer runs)", while the table has **5** A2 campaigns below 20 runs (16, 16, 18,
18, 12) totalling exactly 20 fewer runs. The admission's numeric A2 total (2,500) matches the table;
only its "two campaigns" wording is loose.

### V8 — findings

See the table at the top. F1 is blocking; F2–F5 are minor. F1 is packaging-only: the table, schema,
pinned-code validation, noise/pre-declaration pins and audit arithmetic are all correct. But the
unit's stated seal is the deliverable, and as committed it fails `sha256sum -c`, so it cannot be
accepted until the manifest and the record agree.

### V9 — "run every validation the builder offers": PASS, wording aside

At the pin the builder's CLI is only:

```text
$ cd /…/.worktrees/g7-verify-421559da && /…/.venv/bin/python -m r1.c3.d3.assemble --help
usage: assemble.py [-h] --stage {D.3a,D.3b,HPO-REF} --chunk CHUNK --audit AUDIT
                   [--predeclaration PREDECLARATION] [--d3b-note D3B_NOTE] --out OUT
```

`--check-fallbacks` is **not** present at `421559da`:

```text
$ git merge-base --is-ancestor d667fc345 421559da; echo $?
1                          # not an ancestor
$ git show -s --format='%ci %h %s' d667fc345
2026-11-30 03:27:45 +0100 d667fc345 Bind the engineering G1 entry and reconcile sealed fallback events
```

The flag is a later `main` addition and is D.3b-only. So at the pin the builder offers exactly the
validation the unit ran: `build_table` → `D3.validate_table` + `sigma_from_noise_source` (sha256-checked)
+ pre-declaration sha256, and `write_table` → `D3.validate_table` + pre-declaration + size, followed by
the read-back `validate_g7.py`. Nothing applicable to D.3a was skipped. `RECORD.md:74`'s wording is
still wrong about the pinned builder (F4), but the skip decision is justified.

## Reviewer independence

I did not write the unit and did not modify any unit file, code, note, spec or existing record. I
reviewed the branch from a fresh worktree at `.worktrees/g7-review-20261201`, created the review
branch from `c558a8fd8`, and created a separate scratch worktree at the pinned `421559da` for the
pinned-code validation. I re-derived the §8 checks with a standalone script that imports no `r1` code,
re-ran the committed `validate_g7.py` against the pinned checkout, independently verified the table,
noise-source and pre-declaration sha256s, and reconciled the table's counts to the accepted audit seal
and the admission receipt. The only repository change in this review is this file.

**First review (`c558a8fd8`): NOT ACCEPTED** — F1 blocking, F2–F5 minor.

## Re-check at `9ec905311` (fresh independent re-check, 1 Dec 2026)

Same reviewer; I did not write the unit and did not edit any unit file. I created a fresh worktree at
`9ec905311` and reviewed the delta from `c558a8fd8` plus the carried-over table.

**Branch shape.** Exactly two unit commits from `a72b3026`: the original unit commit `c558a8fd8` and
one fix commit `9ec905311` on top of it. The fix commit is not a merge and changes exactly five files:
`COMMAND.txt`, `RECORD.md`, `SHA256SUMS`, `STEP2_ANALYSIS.json`, and the new `build.log`. No `r1/`
code, authorization, `PLAN`/runbook, table, `ENVIRONMENT.txt`, `VALIDATION.txt`, `SEAL.json` or
`validate_g7.py` changed.

```text
$ git rev-list --parents -n 1 9ec905311
9ec905311df96195b9dca2f7c0713358bc11a411 c558a8fd8c63d79fca438f869e1a40f5ed3d06f1
$ git rev-list --count a72b3026..9ec905311
2
$ git diff --name-status c558a8fd8 9ec905311
M	docs/r1/reports/d3a_g7_20261201/COMMAND.txt
M	docs/r1/reports/d3a_g7_20261201/RECORD.md
M	docs/r1/reports/d3a_g7_20261201/SHA256SUMS
M	docs/r1/reports/d3a_g7_20261201/STEP2_ANALYSIS.json
A	docs/r1/reports/d3a_g7_20261201/build.log
$ git diff --check c558a8fd8 9ec905311 && echo CLEAN
CLEAN
$ git diff --check a72b3026 9ec905311 && echo CLEAN
CLEAN
```

**Disposition of the first-review findings.**

| Finding | Status | Re-check evidence |
|---|---|---|
| F1 | **FIXED** | `build.log` is tracked, 117 bytes, sha256 `17b532cd…`; `sha256sum -c SHA256SUMS` now prints all eight `OK` and exits 0. |
| F2 | **FIXED** | The only `COMMAND.txt` change is the removal of the line-1 trailing space; `git diff --check` is clean for both the fix commit and the whole unit. |
| F3 | **FIXED** | `STEP2_ANALYSIS.json:4` gains `"code_commit": "421559da246170f3dcc53a815f5151b58821d6fb"`; `status` remains `NOT RUN - waits for the coordinator GO in a later card`; command/interpreter/input digests/output path unchanged. |
| F4 | **FIXED** | `RECORD.md:75` now says the pinned `421559da` builder offers no `--check-fallbacks` path (that D.3b-only option is a later `main` addition), so nothing applicable to D.3a was skipped. |
| F5 | **REMAINS MINOR** | The five fix files contain no new input-digest capture; the raw `g7_rows.jsonl`/`g7_rows` verification is still only the documented digest chain (independently corroborated by the accepted audit seal and `ADMISSION.json`). This is the acknowledged known minor. |

**F1 evidence.**

```text
$ cd docs/r1/reports/d3a_g7_20261201
$ wc -c < build.log
117
$ sha256sum build.log
17b532cdb64ffd0add86f857803c0fcd160346006706520784ee417dc2f0226a  build.log
$ cat build.log
{"out": "/data1/zli538/paperb_d3a_20261201/g7_outcome_20261201/r1_d3_outcome_v2.json", "rows": 882, "stage": "D.3a"}
$ sha256sum -c SHA256SUMS
r1_d3_outcome_v2.json: OK
COMMAND.txt: OK
ENVIRONMENT.txt: OK
build.log: OK
VALIDATION.txt: OK
validate_g7.py: OK
SEAL.json: OK
STEP2_ANALYSIS.json: OK
$ echo $?
0
```

**The table is unchanged and still valid.** The table blob is identical at `c558a8fd8` and `9ec905311`
(`9a8a1ded98d8a80e599c00650b7a045fb951c41b`), sha256
`85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0`, 1,199,818 bytes. Re-running
the pinned `D3.validate_table` from `421559da` still prints `VALIDATE_OK` (exit 0), the output is still
byte-identical to `VALIDATION.txt`, my independent full-§8 checker still returns `PASS`, and the
aggregates still reconcile: 882 rows; Σ keeps 3,656; 132 missing-w points; 882 + 3,656 + 3,396 = 7,934
`g7_rows`; Σ worker_runs 17,368; 13 start-final rows (10 `openml_breast_w`, 3 `openml_sonar`).

**Step 2 still not run.** `STEP2_ANALYSIS.json` says `NOT RUN` and carries `code_commit`
`421559da…`; no `d3_analysis_*.json`/`g7_analysis*` file exists in `9ec905311`; `git grep` for
analysis-result vocabulary under the unit directory returns nothing; the only `analyse` occurrences are
the recorded step-2 command and the record's prose. As before, remote SSH is unavailable from this
reviewer, so the remote output path is not independently checked; the branch evidence is consistent
with not having run.

**No new findings.** F1–F4 are fixed and re-verified; F5 remains the single minor. The table, pins,
the committed-artifact seal and the step-2-not-run status are unchanged and correct.

FINAL VERDICT: ACCEPTED WITH MINORS
