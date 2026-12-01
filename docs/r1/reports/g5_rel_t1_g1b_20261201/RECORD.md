# REL-T1-G1B copy of the sealed autoresearch G.1b run (G5-ARPEND A input)

**Task.** `compute/20261201-06`. **Base.** `origin/main` `b732de8f5d6d42761f663bc8dd03002b62141203`
(1 Dec 2026, 16:20 CET). **Copied run.** `g1b-ar-tasl-20261122-a`, node `autoresearch_fixedtokens`
(ENGINEERING_ONLY; no label or evaluation value read). **Host.** TASL-2. **Step.** reviewed
`sweep2/t1_tasl/g5_relcopy.py` (`copy_summary`, kind `ar`) after `g1b_tasl.py assemble` + `summarise` on the sealed
attempt.

**Result.** PASS. The sealed source verified against its `SHA256SUMS` and `SEAL_RECEIPT.json`; the run was assembled
from the sealed attempt into `sealed_g1b/joined_ar_official_20261201/`; `copy_summary` wrote
`docs/r1/reports/g5_rel_t1_g1b_20261201/ar/` with `summary.json`, `ASSEMBLY.json`, `runs.jsonl` and
`COPY_RECORD.json` byte-identically from the checked bytes. 460 rows, 0 failures, no seed in the audit block
7001–7010, no label read. **D21: does not qualify** (`mean_p_wrong_material` 0.0580 < 0.10); that is a verdict, not
a STOP.

## 1. Sealed source (verified before anything was read)

| File | sha256 |
|---|---|
| `…/sealed_g1b/g1b-ar-tasl-20261122-a/autoresearch_fixedtokens/attempt-1/SHA256SUMS` | `5df2876e93337623b9768fd07abc6697e358b4bf329cc96832969e6df20c66e3` |
| `…/attempt-1/job_record.json` | `d4d080185cb3608a457cf0ebd605c486880fb83446c851909fb85b01cbfca77c` |
| `…/attempt-1/SEAL_RECEIPT.json` | `c76774c607b146ed49005e7f46111338c1b82d6fb7d4ce1e544faebe3fda56f8` |
| `…/attempt-1/out.tar` | `3619361ed14ff86fe5a86436aeecfba4ec4f1820b77e3a020486a5c7457f4e7c` |
| AR G.1b spec (`sweep2/t1_tasl/g1b_tasl_ar_spec.json`) | `65da95db375505506e65abac32eaa99f21be914d5a638870f4a03c5b5173f345` |

`sha256sum -c SHA256SUMS` passed in the sealed attempt directory (2/2: `out.tar`, `job_record.json`); the receipt is checked separately. The receipt names run `g1b-ar-tasl-20261122-a`,
node `autoresearch_fixedtokens`, host TASL-2, attempt 1, `stop: null`, `stop_class: null`, `sealed_utc`
`2026-11-24T04:56:35Z`, and its `job_record_sha256` matches the file above. The source was only read.

**Premise correction.** The card lists `summary`, `crosscheck_gate.json`, `ASSEMBLY.json`, `runs.jsonl`. No
`summary.json`/`ASSEMBLY.json`/`runs.jsonl` existed under the sealed AR run (only the sealed attempt's
`job_record.json`, `node.log`, `out.tar`, `SEAL_RECEIPT.json`, `SHA256SUMS`), so the run had to be assembled and
summarised first, exactly as the seven-node copy starts from a joined, gated run directory. Also, the reviewed
`g5_relcopy.py` has **no `crosscheck_gate.json` for kind `ar`**: the AR completion record uses
`noise_floor_copy`/`g1b_sealed_summary` lines and the D6 A `ASSEMBLY`/`runs` copies, as its `ar` branch writes. That
gate copy is a seven-node-only field.

## 2. Assembly and summary (from the sealed attempt)

Worktree: clean `origin/main` `b732de8f5` on TASL-2 at
`/home/dowling/r1_tracks/work/paperB_relcopy_ar_20261201` (new branch `relcopy-ar-20261201`). Assembly destination:
`/home/dowling/r1_tracks/t1_tasl/sealed_g1b/joined_ar_official_20261201/` (a new directory under the G5-AR sealed
root, mirroring `joined_seven_official_20261125`).

```
python3 sweep2/t1_tasl/g1b_tasl.py assemble sweep2/t1_tasl/g1b_tasl_ar_spec.json \
  /home/dowling/r1_tracks/t1_tasl/sealed_g1b/joined_ar_official_20261201 \
  /home/dowling/r1_tracks/t1_tasl/sealed_g1b/g1b-ar-tasl-20261122-a/autoresearch_fixedtokens/attempt-1
python3 sweep2/t1_tasl/g1b_tasl.py summarise --paper-root . \
  /home/dowling/r1_tracks/t1_tasl/sealed_g1b/joined_ar_official_20261201 \
  sweep2/t1_tasl/g1b_tasl_ar_spec.json
```

Both returned rc 0 with empty stderr. The assembled source files:

| File | sha256 |
|---|---|
| `sealed_g1b/joined_ar_official_20261201/summary.json` | `186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613` |
| `…/ASSEMBLY.json` | `a2d26e1e99a59cea1371dcb9246a77f3b5044eb44cf702fbb5a81968ae7bcab3` |
| `…/runs.jsonl` | `e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b` |
| `…/edits.json` | `79e4db3996ccd9fb05c5bb113bce5acfd6b87321d5f77880267a537a8be58e53` |

Summary schema `g1b_tasl_ar_summary/1`, `run_id` `g1b-ar-tasl-20261122-a`, node `autoresearch_fixedtokens`,
`edits_per_node` 4, `n_edits` 4, `n_material` 4, `paired_joint_n` `[30,30,30,30]`, `sigma_joint`
`0.00679369389686993`, `sigma_train` `0.006020430362285262`, `mean_p_wrong_material` `0.05798512674928419`,
`e1_report_proposed_split` `fixed`. D21 checks: `seeds_per_condition_is_30` true, `material_edits_ge_2` true,
`sigma_joint_gt_0` true, `mean_p_wrong_ge_0.10` **false** → `qualifies_D21: false`.

`runs.jsonl`: 460 rows, all `node` = `autoresearch_fixedtokens`, 460 success / 0 failure; train seeds `1001–1030`
and `3001–3030`, split seeds `2001–2030` and `3001–3030`; **no seed in the audit block 7001–7010**. The copy step's
own `g1b_rows` audit-block STOP check also passed.

## 3. The copy (reviewed step, kind `ar`)

```
python3 - <<'PY'
import json, sys
from pathlib import Path
sys.path.insert(0, "sweep2/t1_tasl")
import g5_relcopy as R
spec = json.load(open("sweep2/t1_tasl/g5_tasl_spec.json"))
R.copy_summary(spec, "ar", Path("…/sealed_g1b/joined_ar_official_20261201/summary.json"),
               "docs/r1/reports/g5_rel_t1_g1b_20261201/ar")
PY
```

rc 0, empty stderr. Destination `docs/r1/reports/g5_rel_t1_g1b_20261201/ar/`:

| File | sha256 |
|---|---|
| `ar/summary.json` | `186c51e1657012e698617fae2276a1f834c379845d275bf1ea344a24028d3613` |
| `ar/ASSEMBLY.json` | `a2d26e1e99a59cea1371dcb9246a77f3b5044eb44cf702fbb5a81968ae7bcab3` |
| `ar/runs.jsonl` | `e423c861b13d9f0ec589a8c521dc756eba8ca500c3f42725306af2f6cf86fa6b` |
| `ar/COPY_RECORD.json` | `643a3931b32a0752719ef9ec99324be353df54c9d1a4417c95e3786c5f027a92` |

The summary/ASSEMBLY/runs copies are byte-identical to the assembled source files. `COPY_RECORD.json` records
`kind: ar`, `run_id`, `nodes: ["autoresearch_fixedtokens"]`, `qualifies_D21: {"autoresearch_fixedtokens": false}`,
`sealed_path`/`sealed_assembly_path`/`sealed_runs_path`, the three copy paths and hashes, the
`completion_record_lines` (`noise_floor_copy`, `g1b_sealed_summary`), the `noise_floor.ar.*` fields for G5-ARPEND B,
and `review_must_name`.

Step stdout is byte-identical to `COPY_RECORD.json` and is
`captures/copy_stdout_json.txt` sha256 `643a3931b32a0752719ef9ec99324be353df54c9d1a4417c95e3786c5f027a92`; all
stderr captures are empty (`e3b0c442…`).

## 4. Review record

The independent review must name each copy path and sha256, the sealed source path and its seal, the assembly inputs,
the D21 verdict, and the absence of the audit seed block; it is on branch
`compute-20261201-06-ar-relcopy-review` (verdict in the review file). This record does **not** decide the D21 or
G5-ARPEND A outcome; it supplies the copied inputs the completion record cites.

## 5. Decided alone

Assembled and summarised the sealed AR attempt because the copy step requires an assembled run directory and none
existed; staged that assembly under the sealed G5-AR root, as the seven-node copy staged its joined directory, and
left the sealed attempt untouched. Did not invent a `crosscheck_gate.json` for the AR kind and did not run any new
G.1b job.

## 6. What happens next

Hand the digests above to `local/20261201-05` for the `G5_AR_PREREQUISITES_<YYYYMMDD>.md` completion record
(G5-ARPEND A): this copy is the `noise_floor_copy`/`g1b_sealed_summary` input and the D21 verdict is
`does_not_qualify` (mean_p_wrong 0.058 < 0.10). The coordinator publishes the record after its independent review;
only then can node 8 (`autoresearch_fixedtokens`) leave STOP 15. No G.5 `autoresearch_fixedtokens` campaign or audit
was started.
