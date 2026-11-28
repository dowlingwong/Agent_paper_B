# D.3a production records revision 6 — independent tier-E review

Reviewer: independent subagent (fresh worktree; did not write the unit). Date: 29 Nov 2026.
Task: `compute/20261129-01`. Method: fresh worktree
`/Users/wongdowling/Documents/agent_paper_B-workers/compute/.worktrees/d3a-rev6-review` on
`compute-d3a-prod-rev6-20261129-review` from the deliverable tip; independent hash and diff
checks; re-execution on TASL-2 (`ssh -o BatchMode=yes tasl2`, user `dowling`) against the clean
`fd7e98f3` checkout; no author worktree was modified.

| Item | Value |
|---|---|
| Published base | `origin/main` `fd7e98f37cf05a89baae20d1d84756753d24cf7e` (confirmed with `git ls-remote origin refs/heads/main`) |
| Deliverable branch | `compute-d3a-prod-rev6-20261129` @ `722b2e3114f95112e50c133dd00cdf6242b62d59` (B1 fix; parent `e01b1c0a`) |
| First-pass tip | `e01b1c0ad2dbcfe138a04557f59dd64706d590ca` (all substantive checks below were run at this tip) |
| Record directory | `docs/r1/reports/d3a_production_rev6_20261129/` |
| Review branch | `compute-d3a-prod-rev6-20261129-review`, based on `722b2e31`; the commit that carries this review is the branch head (exact SHA in the delivery message, `git rev-parse HEAD`) |
| Clean checkout used | `/home/dowling/r1_tracks/work/d3a_prod_rev6_20261129/repo` @ `fd7e98f37cf05a89baae20d1d84756753d24cf7e`, `git status --porcelain` empty |
| Harness / shim | `AR_HARNESS_ROOT=/home/dowling/r1_tracks/work/harness_9bb_20261127`; `PYTHONPATH=/home/dowling/r1_tracks/work/d3p7_20261128/pydeps_audit` |
| Host | TASL-2, RTX 4090 `GPU-4d623e76-7587-ee15-a633-46f60d220d94`, driver 535.309.01 |

After this review began, `origin/main` advanced from `fd7e98f3` to `2afd8b21…` (an unrelated
E-INT merge); `fd7e98f3` is still an ancestor and remains the deliverable base. The review covers
`fd7e98f3..722b2e31`; the substantive checks were run at `e01b1c0a`, and the
`e01b1c0a..722b2e31` fix was re-checked separately (see “Re-check at `722b2e31`”). The review
commit's parent is `722b2e31`.

Task card: `tasks/compute/20261129-01-d3a-production-rev6.md` on `origin/coord/coordinator`.
Frozen rev 6 `docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md`, §§2, 10, 14,
sha256 `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227`; PLAN rows
R1-D3-PREDECL-R6 and R1-D3A-RUNID-HOLD.

## Verdict

**ACCEPTED.** The first-pass blocker B1 is resolved at `722b2e31`: both ignored driver status
captures are committed with the recorded hashes, both seals verify (`75/75` and `15/15`, rc 0),
the root now binds `captures/SHA256SUMS`, the five orphaned test servers are stopped and
disclosed, and §9 is corrected. All substantive checks at `e01b1c0a` stand; the fix diff is
record-only and adds no `r1/` code. The re-check is in “Re-check at `722b2e31`” below. No
remaining blocker.

## Blocker B1 (first pass; resolved at `722b2e31`)

`docs/r1/reports/d3a_production_rev6_20261129/SHA256SUMS` lines 4 and 6 list
`./captures/driver_env_pass.status.log` (`ff69ce68cd2c0491fadf5741c7bf4448964735cca5f4a8c30bfcc113a02a42f4`)
and `./captures/driver_env_refusal.status.log`
(`eab7a78bef9ef3c904f3fb2969041f960b7591eb9d46956b84a95c9ac670a056`), and
`captures/SHA256SUMS` lines 4 and 6 list the same two files. Neither file exists in the deliverable
commit: `git cat-file -e e01b1c0a:docs/r1/reports/d3a_production_rev6_20261129/captures/driver_env_pass.status.log`
and the matching `...refusal.status.log` both return 128 (`does not exist in 'e01b1c0a'`). The
checks therefore fail:

```
$ sha256sum -c SHA256SUMS
...
sha256sum:  ./captures/driver_env_pass.status.log: No such file or directory
sha256sum:  ./captures/driver_env_refusal.status.log: No such file or directory
root rc=1, 71 OK, 2 missing
$ (cd captures && sha256sum -c SHA256SUMS)
sha256sum:  ./driver_env_pass.status.log: No such file or directory
sha256sum:  ./driver_env_refusal.status.log: No such file or directory
captures rc=1, 12 OK, 2 missing
```

Root cause: `.gitignore` line 3 is `*.log`; the two files were created in the author's worktree
but never added. They still exist in `/Users/wongdowling/Documents/agent_paper_B-workers/compute/.worktrees/d3a-prod-rev6/docs/r1/reports/d3a_production_rev6_20261129/captures/`
and hash to exactly the values the two sums files record (`ff69ce68…`, `eab7a78b…`), so no
content change is needed. The report itself cites them as evidence:
`D3A_PRODUCTION_REV6_20261129.md` lines 100 and 102.

**Required change (exact).** In the author's worktree, force-add the two existing files without
regenerating them, commit, and push the deliverable branch:

```
cd docs/r1/reports/d3a_production_rev6_20261129
git add -f captures/driver_env_pass.status.log captures/driver_env_refusal.status.log
git commit -m "record(r1): add the two D.3a rev6 driver environment status captures"
git push origin compute-d3a-prod-rev6-20261129
```

Then the committed tip must satisfy both seals (the files' recorded hashes already match, so the
sums files should not be edited):

```
sha256sum -c SHA256SUMS                    # record root: rc 0
(cd captures && sha256sum -c SHA256SUMS)   # captures:   rc 0
```

The author's actual fix also adds `captures/orphan_cleanup.txt`, so the fix tip verifies with
**75/75** root entries and **15/15** captures, not the minimal 73/14 (see “Re-check at
`722b2e31`”).

If the logs are regenerated instead of committed as they are, both `SHA256SUMS` and the report's
§3/§6 evidence must be resealed, and this review re-run.

**Resolved at `722b2e31`.** Both files are now committed with exactly these hashes; the fix
also adds `./captures/SHA256SUMS` to the root sums (M1) and `captures/orphan_cleanup.txt` (M2).
See “Re-check at `722b2e31`”.

## Non-blocking findings (minors)

- **M1 (sealing wording).** `D3A_PRODUCTION_REV6_20261129.md` line 162 says the root
  `SHA256SUMS` "binds this report and `captures/SHA256SUMS`", but the root file has no
  `./captures/SHA256SUMS` entry (it lists the capture files individually). Either add
  `./captures/SHA256SUMS` to the root sums and reseal, or reword line 162 to say the root binds
  the report and every capture listed by `captures/SHA256SUMS`. This is a wording/chain issue, not
  a failed entry today. **Resolved at `722b2e31`:** the root now has
  `05ab8e1c…  ./captures/SHA256SUMS` and both seals verify.
- **M2 (host hygiene).** Five orphaned test servers from earlier guard tests are still pinned to
  CPUs 16–31: PIDs `1709189`, `1709660`, `1710187`, `1736507`, `1737106`
  (`/tmp/d3a_guard_test.*/fake_llama.py`, parent 1, cgroups `session-*.scope`, sleeping). They
  hold only temporary `/tmp/d3a_guard_test.*` lock fds 8/9, not the canonical
  `cpus-16-31.lock`/`gpu0.lock`, and they do no work, but they were present during the record's
  checks and they contradict `D3A_PRODUCTION_REV6_20261129.md` lines 190–191 ("The only compute
  running during this record's checks was the G.5 … CPUs 0–7"). They do not invalidate the
  affinity proof. The author should stop them before a production launch (I did not touch them:
  the task is read-only and they are not my processes) and disclose or remove the sentence.
  **Resolved at `722b2e31`:** all five PIDs are absent (`/proc/<pid>` gone, no `fake_llama.py`
  remains), the G.5 tmux session was not touched, `captures/orphan_cleanup.txt` records the
  cleanup, and §9 no longer claims G.5 was the only compute.
- **M3 (host staging).** `/home/dowling/r1_tracks/work/d3a_prod_rev6_20261129/record` is a partial
  copy of the record (no `run_id_ledger.json`, report or `SHA256SUMS`; extra `captures/test.txt`).
  I therefore ran `check_records.py`, `environment_pin.py` and the scope check from a
  `git archive e01b1c0a` export of the exact committed tree in
  `/tmp/d3a-rev6-review-20261129/`, not from the stale staging directory. Refresh staging before
  it is used as the record. **Still present at `722b2e31`:** the host staging copy is outside the
  commit and does not affect the delivered record or its seals; it remains a non-blocking
  host-staging note.
- **M4 (root cause, optional).** `.gitignore` line 3 (`*.log`) will keep dropping future status
  captures. A targeted negation in `.gitignore` would prevent recurrence, but that is a repo-wide
  change; keeping the fix record-only with `git add -f` is sufficient for this unit.

## Checks re-run (commands and results)

These are the first-pass results at `e01b1c0a`; the `722b2e31` seal re-check is the last
section. The post-fix verdict is ACCEPTED.

### Local hashes and diff

```
sha256sum -c SHA256SUMS                       -> rc 1; 71 OK, 2 missing (B1)
(cd captures && sha256sum -c SHA256SUMS)      -> rc 1; 12 OK, 2 missing (B1)
git diff --name-only fd7e98f3..e01b1c0a | grep -vc '^docs/r1/reports/d3a_production_rev6_20261129/'
                                              -> 0 (record-only diff; no r1/ code)
git rev-list --count fd7e98f3..e01b1c0a       -> 1
git show -s --format='%H %P' e01b1c0a         -> e01b1c0a… fd7e98f3…
sha256sum r1/c3/d3/endpoint_guard.py          -> a1ef4184ad680bf37d5d2b1632b18b50e7706811da18266930b933423129ed92
git show 4196ec47:r1/c3/d3/endpoint_guard.py | sha256sum -> a1ef4184… (same)
```

All five manifest file pins were recomputed from the clean checkout and match:
pre-declaration `a3026628…`, G2 constants `4f5f686b…`, noise `3d12ce05…`, P3 split
`b5967dd7…`, design source `0d696535…`.

### TASL-2 clean checkout

```
PYTHONPATH=/home/dowling/r1_tracks/work/d3p7_20261128/pydeps_audit \
AR_HARNESS_ROOT=/home/dowling/r1_tracks/work/harness_9bb_20261127 \
/home/dowling/r1_tracks/venv/bin/python -B check_records.py --repo-root /home/dowling/r1_tracks/work/d3a_prod_rev6_20261129/repo
-> PASS: manifest 8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257;
   49 records; exemplar 3c588d9bd9c74b5cf350745b758d04b4f94e11ce550f584624b79dd1ad6bcbd9
   rc 0
```

```
pytest -q r1/tests/test_d3_endpoint_guard.py
-> 23 passed in 0.55s

pytest -q r1/tests/test_d3_launchers.py r1/tests/test_d3_g1_chunk.py \
          r1/tests/test_d3_adapter.py r1/tests/test_d3_g8_accounting.py
-> 97 passed in 2.81s
```

### Environment pin, fail-closed

```
environment_pin.py --manifest manifest.json --python <venv> --shim <signed shim> --out /tmp/.../env_pass.json
-> PASS, rc 0; python_path/interpreter_path/interpreter_sha256/shim_tree_sha256/packages all true;
   interpreter ff9b2ac4…, shim 1737028c…, packages 2.4.4 / 3.0.3 / 1.8.0 / 1.17.1

environment_pin.py ... --python /usr/bin/python3 --out /tmp/.../env_refusal_interp.json
-> rc 89; checks python_path=false, interpreter_path=false, interpreter_sha256=false;
   refusal "STOP: signed environment pin mismatch: python_path, interpreter_path, interpreter_sha256"

environment_pin.py ... --shim /tmp/.../empty_shim --out /tmp/.../env_refusal_shim.json
-> rc 89; shim_tree_sha256=false; refusal "STOP: signed environment pin mismatch: shim_tree_sha256"
```

The driver wiring itself was exercised with a temporary `D3A_B` (record symlink to the committed
tree, `D3A_CHECK_ENV_ONLY=1`):

```
D3A_B=/tmp/.../driverB D3A_CHECK_ENV_ONLY=1 D3A_PYTHON=<venv> bash production_driver.sh
-> rc 0; "environment_check_pass"; "environment_only_run stop=before-lease"
D3A_B=/tmp/.../driverB D3A_CHECK_ENV_ONLY=1 D3A_PYTHON=/usr/bin/python3 bash production_driver.sh
-> rc 89; "STOP environment_pin rc=89"; environment_check.json ok=false
   (python_path, interpreter_path, interpreter_sha256 false); CPU lease still free
```

`bash -n production_driver.sh` and `bash -n scope_affinity_check.sh` both return rc 0.

### Scope and inherited affinity

The record's `scope_affinity_check.sh` (same `systemd-run --user --scope -p Delegate=yes
-p MemoryMax=20G -p MemorySwapMax=0` + `taskset -c 16-31` shape) reproduced:

```
parent_cpus=16-31, parent_memory_max=21474836480,
child_cpus=16-31,  child_cgroup == parent_cgroup, rc 0
```

An independent three-level probe (reviewer's own, not the record's script) under the same shape
showed parent, worker and grandchild all in the same scope cgroup with `Cpus_allowed_list: 16-31`
and `memory.max=21474836480`. No GPU, server, campaign or label was touched; the CPU 16–31 lease
was taken for the check and released.

### Run ID, campaign state, host pins

```
find /home/dowling/r1_tracks -maxdepth 5 -name '*d3a-prod-20261128*' -> empty
ps ... | grep campaign_chunk / d3a-prod-20261128 -> empty
tmux ls -> only g5-a2-mlab-cifar10-20261128 (G.5; CPUs 0–7, GPU), untouched
run_id_ledger.json -> run_id d3a-prod-20261128-a, state allocated_unused, used_by []
```

Host values match the manifest: venv resolves to
`/home/dowling/.local/share/uv/python/cpython-3.11.17-linux-x86_64-gnu/bin/python3.11`
sha256 `ff9b2ac4…`; shim tree `1737028c…` with the exact recorded
`find . -type f ! -path '*/__pycache__/*' -print0 | sort -z | xargs -0 sha256sum | sha256sum`
command; packages 2.4.4 / 3.0.3 / 1.8.0 / 1.17.1; model `2959c1b0…`; `llama-server 646caa00…`;
GPU `GPU-4d623e76-7587-ee15-a633-46f60d220d94`, driver `535.309.01`.

### Independent record re-derivation

- Manifest sha256 `8ddc723d…`; exemplar `3c588d9b…`; `chunk_matrix.json` `ff167545…`;
  `run_id_ledger.json` `462085f8…` — all match the report.
- Canonical server argv: `json.dumps(argv, separators=(',', ':'))` gives
  `94ba043497d324cb63e95b14ff56e01642c79c5e39bda1cad4ce33e8839a0517`, matching every record's
  `environment_freeze.server_argv_sha256` and the report.
- All 49 records: manifest `sha256`, retry-ledger `chunk.manifest_sha256`, run id
  `d3a-prod-20261128-a`, attempt `a01/current`, seeds 6201–6218, repetition 0, arm/node,
  status `prepared-engineering-only`, GPU model/UUID, interpreter/shim hashes and server argv
  hash — 0 mismatches; matrix 49 unique `(node, arm)` rows, complete 7×7; 49 record files;
  exemplar byte-identical to `launch_records/A0__digits_mlp__r0.json`.
- `render_records.py --repo-commit fd7e98f3…` run twice on a temp copy: all 49 records, the
  matrix and the exemplar are byte-identical, with the same three hashes as the report.

## Hashes independently reproduced

| Object | sha256 |
|---|---|
| `manifest.json` | `8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257` |
| `launch_A0_digits_mlp_r0.json` / `launch_records/A0__digits_mlp__r0.json` | `3c588d9bd9c74b5cf350745b758d04b4f94e11ce550f584624b79dd1ad6bcbd9` |
| `chunk_matrix.json` | `ff1675456b77006be990a6968e9b40bc4370d42ced69d5dda6e0b9c684c2ce83` |
| `run_id_ledger.json` | `462085f88a7e58a89af7f66cfdc7ba4b7026bae232e2b7a8653a0a9548fba8bc` |
| canonical server argv | `94ba043497d324cb63e95b14ff56e01642c79c5e39bda1cad4ce33e8839a0517` |
| `r1/c3/d3/endpoint_guard.py` (tip and `4196ec47`) | `a1ef4184ad680bf37d5d2b1632b18b50e7706811da18266930b933423129ed92` |
| rev 6 pre-declaration | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| design source | `0d696535d94395c85592c7ac9483790483966bbe0bf48961d132c50aa49b922d` |
| G2 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| noise summary | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| P3 split | `b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569` |
| venv interpreter | `ff9b2ac4362b81c68622ffb1730f7138eb269177d9846399c521a44c5daffb0e` |
| audit-shim tree | `1737028cdd5868c30d331e6f80133e5ec3b1c76f3d4f95df9de960d67370ef07` |
| model GGUF | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| `llama-server` | `646caa007c99a5c9e644dac1c1a6a75f84ed78c5ca08da39a2fb690073d61e5b` |
| `driver_env_pass.status.log` (committed at `722b2e31`) | `ff69ce68cd2c0491fadf5741c7bf4448964735cca5f4a8c30bfcc113a02a42f4` |
| `driver_env_refusal.status.log` (committed at `722b2e31`) | `eab7a78bef9ef3c904f3fb2969041f960b7591eb9d46956b84a95c9ac670a056` |

## What I did not verify

- I did not execute a D.3a campaign or chunk, start a server/probe, or take the GPU lease. The
  chunk branch of the driver remains statically reviewed plus its argv/scope shape; end-to-end
  chunk behaviour on real data is not claimed here.
- I did not run the full test suite; only the two specified sets (23 + 97).
- I did not re-run the endpoint identity chain against a live server; I verified the guard's
  unchanged code hash and its 23 tests.
- I did not test OOM enforcement under the 20 GiB scope; I verified `memory.max` and cgroup
  inheritance, not memory-pressure behaviour.
- I did not re-verify the broader rev 6 pre-declaration beyond §§2, 10 and 14, and I did not
  re-run P10/P11 or the D.3a note/P9 work (outside this unit).
- I did not audit the G.5 `audits-wave2` job or its outputs; I only confirmed it still runs on
  CPUs 0–7/GPU and did not touch it.
- I did not modify the author's `.worktrees/d3a-prod-rev6` or `compute` worktrees; all temporary
  files were under `/tmp` on the host or the review worktree.

## Residual minors

M1 and M2 are resolved at `722b2e31`. M3 (the separate host staging copy is still partial) and M4
(the optional `.gitignore` exception) remain non-blocking and do not affect the committed record
or its seals. No blocker remains.

## Re-check at `722b2e31` (B1 fix)

Scope: only the diff `e01b1c0a..722b2e31`, both seals at the fix tip, and this review update. I
did not re-run the substantive checks from `e01b1c0a`; they stand.

The fix diff is six files, all inside the record directory, with no `r1/` code:

```
M  D3A_PRODUCTION_REV6_20261129.md
M  SHA256SUMS
M  captures/SHA256SUMS
A  captures/driver_env_pass.status.log
A  captures/driver_env_refusal.status.log
A  captures/orphan_cleanup.txt
```

The two added status logs are byte-identical to the author's worktree copies and hash to exactly
the values the previous sums recorded (`ff69ce68…`, `eab7a78b…`); the report's §9 is corrected and
`captures/orphan_cleanup.txt` records the cleanup. The doc hash is `ecef5dc9…`.

Seals at the fix tip (clean detached checkout of `722b2e31`, `git status --porcelain` empty):

```
record root: 75 lines, sha256sum -c -> rc 0, 75/75 OK
captures/:   15 lines, sha256sum -c -> rc 0, 15/15 OK
root contains       05ab8e1cd9f7caae74e53a4cc38009cfc8198c0152bc9e71829b8c2212bab362  ./captures/SHA256SUMS
captures contains   ceca715500d3e176cbdb705437cdd1c00a9d5fab35773c1a47a32017a71bee87  ./orphan_cleanup.txt
doc                 ecef5dc9d837b1fc1ad9e4ca5d53d9c35340e84515e842d8557b76c52bab7ab7
status logs         ff69ce68… / eab7a78b…
```

Orphan cleanup: all five PIDs are absent (`/proc/1709189`, `/proc/1709660`, `/proc/1710187`,
`/proc/1736507`, `/proc/1737106` gone; no `fake_llama.py` process remains). The G.5
`g5-a2-mlab-cifar10-20261128` tmux session is still present and was not touched; the cleanup
targeted only the five exact PIDs.

M1 is resolved by the root `./captures/SHA256SUMS` entry; M2 is resolved by the cleanup and its
capture; M3 (host staging copy still partial) remains outside the commit and non-blocking; M4
(optional `.gitignore` exception) remains optional.

**Verdict after re-check: ACCEPTED. No remaining blocker.**
