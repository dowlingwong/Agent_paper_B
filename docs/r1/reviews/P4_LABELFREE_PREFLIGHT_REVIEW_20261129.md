# Independent tier-E review — P.4 phase-1 label-free Ada preflight (`compute/20261129-03`)

- Reviewed base: `origin/main` `67292ac46a7d21a0bcd5a9434b344c5d27ea2531` (the published-PLAN guard-fix merge).
- Deliverable: `origin/compute-p4-labelfree-20261129` @ `57711b4f21efc9089e7e875d67aae78fa1327e1e`
  (one docs-only commit on the base; record at `docs/r1/reports/p4_labelfree_20261129/`).
- Review branch: `compute-p4-labelfree-20261129-review` (this document is its only change).
- Reviewer: fresh, independent, read-only over the deliverable and read-only `ssh ada_server`
  inspections. No label, test, sealed or SFT artefact was opened; no GPU/CPU job was started; no
  deliverable branch content was modified.

**Verdict: ACCEPTED WITH MINORS.** Every material claim in the record checks out: the driver is
label-free, the fixed `dataset._verify_published` is the code that ran, the additions-only PLAN
result and the mutated-sidecar refusal are both real, and the signed spec/table/release hashes
match. There is no blocking finding. One packaging defect must be fixed before merge: the sealed
`captures/preflight.log` is not in the commit because the repository-wide `*.log` ignore rule
silently dropped it. Its actual Ada bytes match the recorded hash, so no rerun is needed.

| # | Check | Result |
|---|---|---|
| 1 | `preflight.py` never calls `p4_lib.inputs` / `data_build` / `sft-dev` / `test_path` | **PASS** |
| 2 | Fixed `_verify_published` imported before `_phase1(clone)` touches `sys.path` | **PASS** |
| 3 | Authority `PASS` (`main 67292ac4`, clone `0b465954`); mutated classification `REFUSED` in scratch | **PASS** |
| 4 | Record/capture hashes and seals | **PASS (4/5 files)**; `preflight.log` absent from the commit — bytes verified on Ada (minor 1) |
| 5 | Table/release/env/harness/spec/host-config hashes against the signed spec | **PASS** |
| 6 | Card 4 empty, leased; no training; GPU-hours lease-only | **PASS** (hardening observation, minor 4) |
| 7 | Branch docs-only; nothing under `r1/` changed | **PASS** |
| 8 | Ada job directory read-only inspection | **PASS** |

## 1. The driver is label-free

I read `preflight.py` end to end (263 lines, sha256 `5b07b2e03b18dc91845e041d83bfcda32bbc54d5b9d6fdf0dfa2235dd1513b6c`)
and enumerated its calls with an AST walk:

```
p4_lib._job_host, check_venv_gpu, clone_full, configs, env3_freeze, gpu_identity,
host_class_of, host_identity, lease_binding, load_spec, stage, stage_harness,
table_inputs, validate_spec, verify_ada_venv
fixed_dataset._verify_published
```

There is no call to `p4_lib.inputs`, `data_build`, any `sft-*`/`trackp` step, `test_path`, or a
training/evaluation entry point. `table_inputs` contains the substring “inputs” but is the table
half of staging: it moves `proposals.jsonl`, `configs.json`, `build.json` and hashes them against
the SFT config pins; it does not open a label file. `configs()` runs `trackp.py --check-config`
(placeholder scan only); `stage()` downloads registry weights and pool tokenizers; neither reads
labels or trains.

The only label-file operations are `sha(job / "label_block.traindev.jsonl")` (hash only; the file
is never opened for text/JSON parsing), the receipt hash, and `json.loads(RECEIPT.json)` to read
`inputs.label_block_sha256`. No label row is parsed, joined, counted or evaluated. The record
carries `label_read: false`, `sft_step: false`, `gpu_training: false`
(`captures/preflight_record.json:57,94,120`) and `release_metadata.content_parsed: false`
(`:106`). The Ada job directory confirms the operational side: it has no `out/` and no `data/`
directory, only `paper`, `scratch_mutated`, `table`, `release`, `models`, `hf`,
`autoresearch_harness` and the record/seal files.

## 2. The PASS came from the fixed code, not the old clone

`preflight.py:86-89` sets the fixed checkout first on `sys.path` and imports both modules before
the clone exists:

```python
sys.path.insert(0, str(repo))
sys.path.insert(0, str(repo / "r1" / "scripts" / "htcondor" / "trackp_p4"))
import p4_lib
from r1.c3 import dataset as fixed_dataset   # fixed code, imported before the clone path is added
```

`p4_lib._phase1(clone)` (`p4_lib.py:546-551`) inserts the clone at `sys.path[0]`, but that happens
only inside `env3_freeze`, i.e. after line 89. `fixed_dataset` is therefore already bound to the
fixed repo's `r1/c3/dataset.py`. The two candidate implementations are different:

```
0b465954: def _verify_published(root: Path, paths: list[str]) -> None:        # exact bytes only
67292ac4: def _verify_published(root: Path, paths: list[str], *, p4_plan_additions: bool = False)
```

The old function has no `p4_plan_additions` keyword, so `fixed_dataset._verify_published(..., p4_plan_additions=True)`
could not even be called against the old code without a `TypeError`. And the run's inputs force the
fixed path: the clone is at the signed data pin `0b465954`, whose `docs/r1/PLAN.md` differs from
published `main` (`0b465954` PLAN `46897b98…`, `67292ac4` PLAN `fddf834b…`; `git diff --numstat`
reports `99 0`, so the old PLAN is a strict line-ordered subset). The old exact-bytes check would
have refused; the recorded `authority.result = PASS` with `p4_plan_additions = true` is only
reachable through the fixed function. On Ada the fixed checkout was clean at `67292ac4`; the
clone was at `0b465954`.

## 3. Authority PASS and mutated-authority refusal

`captures/preflight_record.json`:

```
authority: attempt 1, main_sha 67292ac46a7d21a0bcd5a9434b344c5d27ea2531,
           p4_plan_additions true, result PASS
clone:     commit 0b46595418bb21dc0e8e5b234b30f2a84ac5082c,
           origin_main 67292ac46a7d21a0bcd5a9434b344c5d27ea2531
refusal:   result REFUSED, path results/r1/evidence/C3_sweep_classification_20261028.json,
           error "published origin/main differs from evidence authority: results/r1/evidence/C3_sweep_classification_20261028.json"
```

I checked the four authority paths between the two commits: only `docs/r1/PLAN.md` changes
(`M`, 99 insertions, 0 deletions); the authorization note, the sweep index and the classification
sidecar are byte-identical (`563374f6…`, `812468e2…`, `bb6d891c…` at both commits). That is exactly
the additions-only case the fixed guard is supposed to accept, and exactly the three files it must
still refuse to see changed.

The refusal is a real scratch-copy mutation, not a change to the deliverable clone:

```
$ ssh ada_server 'git -C .../runs/p4-labelfree-20261129-a/paper status --porcelain'
(empty)
$ ssh ada_server 'git -C .../runs/p4-labelfree-20261129-a/scratch_mutated status --porcelain'
 M results/r1/evidence/C3_sweep_classification_20261028.json
$ ... compare bytes ...
clone == HEAD: True; scratch first byte changed: True (b'z' vs b'{'); scratch == clone: False
```

The scratch copy is the separate `scratch_mutated/` tree; the data clone is clean at `0b465954`.
The error string matches the fixed function's non-PLAN branch (`dataset.py:240`) verbatim.

## 4. Hashes of the record and captures

Computed from the committed bytes in `docs/r1/reports/p4_labelfree_20261129/`:

| Object | Recorded | Actual | Result |
|---|---|---|---|
| `captures/preflight_record.json` | `7e1798210b3092f23d256c62136745985850ac8e76821aee51de711f7cf605ae` | same | OK |
| `captures/preflight.log` | `ec7feb6b7e9dadffffd85bdef853c17f86d92190a215631bdc32dc0cd28e5c45` | absent from commit; Ada original hashes `ec7feb6b…` | **MISSING (minor 1)** |
| `captures/job_SHA256SUMS.txt` | `8984c19c73a15af063f18a2eaa4f47b1fb5e45028ce6648e6d23a3382536a731` | same | OK |
| `captures/host.txt` | `105cd371aef720eb62c1d48b01bfbfd7e070184f6b0658ab47d6e26229e403be` | same | OK |
| `preflight.py` | `5b07b2e03b18dc91845e041d83bfcda32bbc54d5b9d6fdf0dfa2235dd1513b6c` | same | OK |
| `captures/SHA256SUMS` | (seal itself) | `d492b3a51609ae9def9b9633e79a5405d152b6cc51e0c9b717408c4e41a3afe4` | OK |
| `SHA256SUMS` (record root) | (seal itself) | `ccf9472198850289600a0d66e25ba8b8a51d859155bc9924897214bf5de4c880` | OK |
| `P4_LABELFREE_PREFLIGHT_20261129.md` | not listed in the doc | `bf3ca7ab86b88eecea76c9a8ea65f79a1e0cb9c0f96edfad9ce5461eb6fad0a7` | OK |

`shasum -a 256 -c` in the record root and in `captures/` passes for every file that is present;
both fail to open `./captures/preflight.log`, and the root seal additionally fails to open
`./__pycache__/preflight.cpython-314.pyc`. The latter is a local Python 3.14 by-product, not a
deliverable artefact (the Ada venv is 3.12.10); it should not be in the seal.

The missing log is a repository ignore-rule effect:

```
$ git check-ignore -v docs/r1/reports/p4_labelfree_20261129/captures/preflight.log
.gitignore:3:*.log    docs/r1/reports/p4_labelfree_20261129/captures/preflight.log
```

The actual file is at `/data1/zli538/paperb_p4_20261129/preflight.log` on Ada (320 bytes), hashes
`ec7feb6b…`, and ends with `PREFLIGHT_EXIT=0`; it is the run's stdout, written by
`run_preflight.sh` next to the job directory, and it matches the hash the record asserts. The
seal is therefore truthful about the bytes but not self-contained in a fresh checkout.

## 5. Signed-spec bindings

| Object | Record | Signed spec / source | Result |
|---|---|---|---|
| spec | `d9ab62698828adc459c8084c17e2ffd4ae000df71957a155d9e0cb83bf6d5ca6` | actual file at `67292ac4` hashes `d9ab6269…` | OK |
| host config | `bb0c7251a5d47e04e82e33c738160be317bfbf59984b82a0d611b0798c4fa908` | `hosts.ada_rtx6000.host_config.sha256` | OK |
| SFT config | `093fffd71c9fa8b99a47a9a7bef908f6c66ff2c1e77663213ea15d0ef0f9f118` | `sft_config.sha256` | OK |
| proposals | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` | `tables.sweep1_v3.sha256.proposals.jsonl` | OK |
| configs | `b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df` | `tables.sweep1_v3.sha256.configs.json` | OK |
| build | `7f56619c2cc5ef2145ace44350baac3bc7906433e279a284e9627a2452e1b643` | `tables.sweep1_v3.build_json_sha256_on_deepthought` | OK |
| label block | `6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a` | `labels.partition_sha256` | OK |
| receipt | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` | `labels.receipt_sha256` | OK |
| source block | `cdae9c3f16d08d7db6309590384db9c390598947a58fea80f5c5c2e250cf9aca` | `labels.source_block_sha256` + `p4_lib.SOURCE_BLOCK_SHA256` | OK |
| env3 freeze | `identical`, venv `50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08` | `env3.freeze_sha256` | OK |
| harness | `897d83c8efa364ec2fdd37288241cc42e01d7274` | `harness_commit` | OK |

The signed label freeze at the clone pin hashes `d0c8d10aa2f6728dd135481b9dde1a4345410272ee67bada0ce93a5be01f7914`,
contains `approved: true` and the source block `cdae9c3f…`, matching the recorded freeze block.
The env3 record is `status: identical`, 121 lines, sorted freeze `e607c1d8…`, venv freeze
`50238e5a…`; the pinned hash equals the spec's. The table record has 24 registry weight files and
6 pool tokenizers, matching the document's counts.

## 6. Card, lease and “no training”

The record has card 4 `GPU-379470db-a02e-893a-57a0-71b119173890`, driver `545.23.08`, compute
capability 8.9, `49140 MiB`; `card_processes_start: []` and `card_processes_end: []`; lease
`/data1/zli538/r1_locks/gpu4.lock`, acquired `2026-11-29T00:41:14Z`, descriptor 4, wall clock
227.4 s. `captures/host.txt` (00:47Z, two minutes after the run) records `--- compute apps ---
none` and the same UUID. The lock directory exists with `gpu4.lock` present. The record says
`gpu_training: false` and the document states the span is lease-only engineering time, not
training, and does not count against the 40 GPU-h training figure. I found no training artefact
in the job directory.

One hardening observation: `nvidia_compute_apps()` returns `[]` on a non-zero `nvidia-smi` exit
(`preflight.py:53-56`), so the empty-card gate is not fail-closed and the record has no query-status
field. In this run the later `gpu_identity` and `check_venv_gpu` both used `nvidia-smi`/CUDA
successfully and `host.txt` independently shows `none`, so the card really was empty; the code
should still record the query result rather than treating a failed query as “empty”.

## 7. Branch scope

```
$ git diff --name-only 67292ac4..57711b4f -- r1/ | wc -l
0
$ git diff --name-only 67292ac4..57711b4f
docs/r1/reports/p4_labelfree_20261129/P4_LABELFREE_PREFLIGHT_20261129.md
docs/r1/reports/p4_labelfree_20261129/SHA256SUMS
docs/r1/reports/p4_labelfree_20261129/captures/SHA256SUMS
docs/r1/reports/p4_labelfree_20261129/captures/host.txt
docs/r1/reports/p4_labelfree_20261129/captures/job_SHA256SUMS.txt
docs/r1/reports/p4_labelfree_20261129/captures/preflight_record.json
docs/r1/reports/p4_labelfree_20261129/preflight.py
```

One commit on the base (`57711b4f record(r1): …`), seven files, all under the record directory.
`git diff --check` is clean. No code, spec, config, authority or `r1/` path changed.

## 8. Ada inspection (read-only)

```
fixed repo HEAD        67292ac46a7d21a0bcd5a9434b344c5d27ea2531  (clean)
clone HEAD             0b46595418bb21dc0e8e5b234b30f2a84ac5082c  (clean, shallow=false)
clone origin/main      67292ac46a7d21a0bcd5a9434b344c5d27ea2531
job dir                paper/ scratch_mutated/ table/ release/ models/ hf/
                       autoresearch_harness/ preflight_record.json SHA256SUMS
scratch status         only "M results/r1/evidence/C3_sweep_classification_20261028.json"
job record sha256      7e1798210b3092f23d256c62136745985850ac8e76821aee51de711f7cf605ae
job SHA256SUMS sha256  8984c19c73a15af063f18a2eaa4f47b1fb5e45028ce6648e6d23a3382536a731
ada log sha256         ec7feb6b7e9dadffffd85bdef853c17f86d92190a215631bdc32dc0cd28e5c45
id -u zli538           1008
```

The Ada tree confirms the clone/fixed pins, the separate scratch mutation, the record hashes and
the absence of SFT/data outputs. The record document's `uid 1011` claim is the one factual
mismatch: the capture and the host both say `1008` (see minor 3).

## Minors

1. **`captures/preflight.log` is sealed but not committed (fix before merge).** Both
   `captures/SHA256SUMS` and the root `SHA256SUMS` list it, but `*.log` at `.gitignore:3` means
   `git add` skipped it; a fresh checkout's `shasum -c` cannot verify the seal. The real Ada file
   exists and hashes `ec7feb6b…`, so the fix is packaging only: `git add -f` the log (or store it
   as `preflight.log.txt`) and regenerate both seals. No rerun is needed.
2. **The root `SHA256SUMS` lists `./__pycache__/preflight.cpython-314.pyc`.** That is a local
   Python 3.14 by-product, not a deliverable (Ada runs 3.12.10). Drop the line when regenerating
   the seal.
3. **The record document says `uid 1011` (`P4_LABELFREE_PREFLIGHT_20261129.md:23`); the capture
   and `id -u` say `1008`.** The capture is authoritative; correct the prose.
4. **The empty-card gate is not fail-closed.** `nvidia_compute_apps()` collapses a failed
   `nvidia-smi` query to `[]`; record the query return code/status, or make a failed query a STOP.
   This run is corroborated by `gpu_identity`, `check_venv_gpu` and `host.txt`, so it is a
   hardening item, not a finding against this preflight.
5. **Observation, not a task defect.** The metadata-only release step checks
   `receipt.inputs.label_block_sha256` but not `receipt.inputs.proposals_sha256`
   (`b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4`, the P4-F2 A sealed v2 pin)
   or `integrity.pass`; both are label-free metadata checks and would narrow the surface left to
   the real label path.

## Verdict

**ACCEPTED WITH MINORS.** No block. The label-free claim, the fixed-code provenance of the PASS,
the additions-only authority result, the scratch-copy refusal and all signed-spec/table/release
hashes are independently confirmed. Fix minors 1–2 before merge (they are the same seal
regeneration), correct minor 3, and keep minors 4–5 as hardening notes. No SFT, label read, GPU
training or deliverable-branch edit was performed in this review.
