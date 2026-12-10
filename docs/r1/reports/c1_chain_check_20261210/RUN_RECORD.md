# C1 label-free chain check — run record (10 December 2026)

**Task.** `local/20261210-02` condition C1 (Compute part): run the A§7.4 (3) label-free
chain check once before the T0 test release, from the accepted `c1-chain-checkout-20261210`
bytes. A§7.4 (4) / R1-SWEEP1-RELEASE-COMPAT-SCOPE.

**Verdict.** **PASS**, exact mode: exit code 0, `"pass": true`, 576/576 campaigns passed,
0 campaign failures, 10,011 proposals, 963 kept proposals, 0 kept duplicates, 0 kept
no-ops. `label_values_read: false`, `evaluation_values_read: false`.

## Code and inputs

| Item | Value |
|---|---|
| Code worktree HEAD | `3c5d359779cd903bf1a280ca828fec8743137e49` (`c1-chain-checkout-20261210`; clean) |
| `r1/c3/c1_rates.py` | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` |
| `r1/c3/dataset.py` | `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` |
| `r1/c3/features.py` | `61309a3b834e8a0902dfcbda904b43cea4ba40790bd0b4dfca69d4e96dc9be33` |
| `r1/c3/release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Data root HEAD | `3522e59bf52e738c92981a1ffde67527059f071b` |
| Data root `refs/remotes/origin/main` | `136976010589d2005829c740a9dbfc9149bbd21e` (= live `origin/main`) |
| Published `docs/r1/PLAN.md` in data root | `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca` (= published main) |
| Harness root / commit | `/work/dwong/paperb/src/autoresearch_harness` / `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` |
| Interpreter | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` |
| Host | `deepthought.etp.kit.edu` (`dwong`) |

The run used `binding-r9.json`, a byte-for-byte copy of Local's binding with only the
sweep-1 classification path changed from the sealed `/ceph/...` path to the identical
`/work/.../results/r1/evidence/C3_sweep_classification_20261028.json` bytes (sha256
`bb6d891c499f0fc187726ed7c8c1e1bce107a029b9106ccb95115989c0c0f1dc`), as the B1 review
requires. The sweep-1 index, both proposal tables and both train/dev receipts retain
their A§7.1 pins.

## Command

```text
cd /work/dwong/c1_chain_check_20261210/code-r9b
TMPDIR=$(mktemp -d /tmp/c1chain.XXXXXX) PYTHONDONTWRITEBYTECODE=1 \
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
AR_HARNESS_ROOT=/work/dwong/paperb/src/autoresearch_harness \
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m r1.scripts.c1_chain_check_run \
  --binding /work/dwong/c1_chain_check_20261210/binding-r9.json \
  --out-dir /work/dwong/c1_chain_check_20261210/attempt-06
```

## Output hashes

| Artifact | SHA-256 |
|---|---|
| `attempt-06/chain_check.json` | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` |
| `attempt-06/run_record.json` | `f0d059917281e364d8e79784e8d6ffa32311a84e3544d04c1b58fb39d76a29cd` |
| `attempt-06/SHA256SUMS` | `a674c4b510cf9311ae3f662c00aac1e762b8bd2d041a9e6810974f5f43429d62` |
| `binding-r9.json` | `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f` |

`SHA256SUMS` records `c96994c6…  chain_check.json`; the file hash matches it.

## Attempts

Two setup attempts failed before any input was read; neither changed code or inputs.
`attempt-04` staged the accepted code with `git archive` (no `.git`), so the sealed
sweep-1 builder commit `ab79b4ce` was unavailable. `attempt-05` used a real detached
worktree but did not export `AR_HARNESS_ROOT`, so the builder's harness import refused.
`attempt-06` used the same accepted code bytes in a real worktree with the harness root
and passed. The attempt logs and return codes are under `attempts/`.

## Scope and next step

This is the label-free chain check only: campaign ids, counts and hashes; no label or
evaluation value was read. Commit these bytes before the T0 test release row. The bound
C1 analysis runs once after that release from the same code bytes.
