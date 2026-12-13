# Compute handoff revision — C1 replacement label-free chain check

for: compute

**Task.** `local/20261213-11`, revising the `local/20261213-03` handoff after Compute STOP `18a16e60`.

**Immutable execution code pin.** `63824c96380b4771e7bde3bff45a56aa063539bb` on `local-20261213-03-c1-chain-rebind`. Later commits are documentation-only.
**Binding.** byte-identical `docs/r1/reports/c1_chain_check_20261210/binding-r9.json`, sha256 `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f`.

No C1 rate, test label, evaluation value, release or retry is authorized. Run only the label-free chain check.

## 1. Preserved STOP scene and non-destructive rule

`/work/dwong/s2_audit_20261122/paper` is dirty at `3522e59bf52e738c92981a1ffde67527059f071b`: modified `docs/r1/PLAN.md`, three untracked audit `.pid` files and four untracked evidence directories. The pin object is absent there. **Do not reset, clean, stash, checkout, fetch or write in that tree.** It may hold audit evidence.

The revision uses a new clean detached checkout and reads the old tree only as a byte source for the exact train/dev inputs. A private mount namespace then presents the new checkout at the binding's original absolute `paper_root` path. The underlying dirty tree is never modified, and the binding remains byte-identical.

## 2. Input inventory and original equivalent

| Input | Absolute path used by the byte-identical binding | Expected hash / count | Location |
|---|---|---|---|
| Code pin | new checkout, mounted at `/work/dwong/s2_audit_20261122/paper` | `63824c96380b4771e7bde3bff45a56aa063539bb` | new clean clone |
| Binding | `/work/dwong/s2_audit_20261122/paper/docs/r1/reports/c1_chain_check_20261210/binding-r9.json` | `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f` | tracked at pin |
| Amendment | `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` | tracked at pin |
| Sweep-1 table | `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table` | build `c14a68ae…`, configs `b585b727…`, proposals `b713c423…` | external, read-only |
| Sweep-2 table | `/work/dwong/s2_audit_20261122/table` | build `bbb2a95c…`, configs `de6d63b5…`, proposals `379b17ca…` | external, read-only |
| Sweep-1 train/dev receipt | `/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/traindev/RECEIPT.json` | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` | external, read-only |
| Sweep-2 train/dev receipt | `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev/RECEIPT.json` | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` | external, read-only |
| Sweep-1 index | `results/r1/pilot/C3_sweep_index_20261028T033315Z.json` | `812468e26c0901a6cb5b3241f44a46fd4d1d2e498d172b76d63b1e91f6d835ab` | tracked data; copy byte-for-byte |
| Sweep-1 classification | `results/r1/evidence/C3_sweep_classification_20261028.json` | `bb6d891c499f0fc187726ed7c8c1e1bce107a029b9106ccb95115989c0c0f1dc` | tracked data; copy byte-for-byte |
| Noise summary | `results/r1/noise/D28_REPAIR_20261027/summary.json` | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` | tracked data; copy byte-for-byte |
| Sweep-2 batch/index | `results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/` | index `b4697c496ca00659b8768afad238ae1bd20e1335597dd6a69cfdc1a23b7460b4`; `EXTRACT.json` and chunk manifests verified by `sweep2_batch.verify` | **inside dirty tree's untracked evidence dir**; copy read-only |
| Root ledgers | exact paths named by the two indexes after sweep-1 classification remap | 288 sweep-1 + 288 sweep-2 = **576**; every SHA-256 must equal attempt-06 `input_bindings.<source>.ledgers` | copy only the exact files; any under untracked evidence dirs are read from there without writing |
| Original receipt | `docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json` | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` | tracked comparison record |

The three `C3_audit_EVIDENCE_*` directories and three `.pid` files are **not** copied wholesale. The modified old `docs/r1/PLAN.md` is not copied; the new checkout supplies the published PLAN bytes. The staging script below copies only the named metadata, sweep-2 batch and exact ledger set.

## 3. Stage a new clean checkout (host commands)

Use fresh paths; nothing below deletes or rewrites an earlier attempt.

```bash
set -euo pipefail
OLD=/work/dwong/s2_audit_20261122/paper
NEW=/work/dwong/c1_chain_rebind_20261213/paper-attempt-02
PIN=63824c96380b4771e7bde3bff45a56aa063539bb
OUT=/work/dwong/c1_chain_rebind_20261213/attempt-02
test ! -e "$NEW"
test ! -e "$OUT"
git -C "$OLD" status --porcelain > /work/dwong/c1_chain_rebind_20261213/dirty-before.txt
git clone --no-hardlinks https://github.com/dowlingwong/Agent_paper_B.git "$NEW"
git -C "$NEW" fetch origin local-20261213-03-c1-chain-rebind
git -C "$NEW" checkout --detach "$PIN"
test "$(git -C "$NEW" rev-parse HEAD)" = "$PIN"
test "$(sha256sum "$NEW/docs/r1/reports/c1_chain_check_20261210/binding-r9.json" | cut -d' ' -f1)" = \
  "d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f"
```

## 4. Copy and verify only the exact label-free inputs

Run from the new checkout. This reads the old tree and writes only `$NEW`; it does not invoke the chain check.

```bash
set -euo pipefail
cd /work/dwong/c1_chain_rebind_20261213/paper-attempt-02
PYTHONPATH="$PWD" /ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B - <<'PY'
import hashlib, json, os, shutil
from pathlib import Path
from r1.c3 import c1_rates as C

old = Path("/work/dwong/s2_audit_20261122/paper")
new = Path.cwd()
binding = C.load_binding(new / "docs/r1/reports/c1_chain_check_20261210/binding-r9.json")
receipt = json.loads((new / "docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json").read_text())

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def copy_rel(relative):
    src, dst = old / relative, new / relative
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

for relative in (
    "results/r1/pilot/C3_sweep_index_20261028T033315Z.json",
    "results/r1/evidence/C3_sweep_classification_20261028.json",
    "results/r1/noise/D28_REPAIR_20261027/summary.json",
    "results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a",
):
    copy_rel(relative)

assert sha(new / "results/r1/pilot/C3_sweep_index_20261028T033315Z.json") == \
    receipt["input_bindings"]["sweep1"]["sweep_index_sha256"]
assert sha(new / "results/r1/evidence/C3_sweep_classification_20261028.json") == \
    receipt["input_bindings"]["sweep1"]["classification_sha256"]
assert sha(new / "results/r1/noise/D28_REPAIR_20261027/summary.json") == C.NOISE_SHA256
assert sha(new / "results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json") == \
    receipt["input_bindings"]["sweep2"]["sweep_index_sha256"]

for source in C.SOURCES:
    spec = binding.sources[source]
    index = json.loads(Path(spec["index"]).read_text())
    if source == "sweep1":
        index = C._apply_sweep1_classification_remap(index, spec["classification"], binding.paper_root)
    paths = C._active_ledger_paths(source, index, binding.paper_root)
    expected = receipt["input_bindings"][source]["ledgers"]
    assert len(paths) == len(expected) == 288
    for (instance, mode), path in paths.items():
        campaign = C.campaign_id(source, instance, mode)
        assert sha(path) == expected[campaign], campaign
        relative = path.resolve().relative_to(old.resolve())
        destination = new / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        assert sha(destination) == expected[campaign], campaign

for spec, expected in (
    (binding.receipts["sweep1"]["traindev"], "f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1"),
    (binding.receipts["sweep2"]["traindev"], "de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c"),
):
    assert sha(spec["path"]) == expected
print(json.dumps({"ledgers": 576, "label_values_read": False, "evaluation_values_read": False}))
PY
test -z "$(git diff --name-only)"
test -z "$(git diff --cached --name-only)"
git -C /work/dwong/s2_audit_20261122/paper status --porcelain > /work/dwong/c1_chain_rebind_20261213/dirty-after-staging.txt
cmp /work/dwong/c1_chain_rebind_20261213/dirty-before.txt /work/dwong/c1_chain_rebind_20261213/dirty-after-staging.txt
```

Expected untracked data in `$NEW` is allowed; any tracked modification is a STOP. The old tree's status must be byte-identical before and after staging.

## 5. Run in a private read-only mount namespace

The bind mount makes the new checkout visible at the binding's original path without changing the underlying dirty tree. If user/mount namespaces are unavailable, **STOP**; do not fall back to the dirty checkout.

```bash
set -euo pipefail
OLD=/work/dwong/s2_audit_20261122/paper
NEW=/work/dwong/c1_chain_rebind_20261213/paper-attempt-02
OUT=/work/dwong/c1_chain_rebind_20261213/attempt-02
unshare --user --map-root-user --mount --propagation private bash -euo pipefail <<'SH'
mount --bind "$NEW" "$OLD"
mount -o remount,bind,ro "$OLD"
cd "$OLD"
test "$(git rev-parse HEAD)" = "63824c96380b4771e7bde3bff45a56aa063539bb"
test -z "$(git diff --name-only)"
test -z "$(git diff --cached --name-only)"
tmp=$(mktemp -d /tmp/c1rebind.XXXXXX)
TMPDIR="$tmp" PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  AR_HARNESS_ROOT=/work/dwong/paperb/src/autoresearch_harness \
  /ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m r1.scripts.c1_chain_check_run \
  --binding /work/dwong/s2_audit_20261122/paper/docs/r1/reports/c1_chain_check_20261210/binding-r9.json \
  --out-dir /work/dwong/c1_chain_rebind_20261213/attempt-02
SH
git -C /work/dwong/s2_audit_20261122/paper status --porcelain > /work/dwong/c1_chain_rebind_20261213/dirty-after-run.txt
cmp /work/dwong/c1_chain_rebind_20261213/dirty-before.txt /work/dwong/c1_chain_rebind_20261213/dirty-after-run.txt
```

The namespace is read-only for the code/data checkout; the only write is the new `$OUT` directory. The old tree's status must remain byte-identical after the run.

## 6. Required return and like-for-like acceptance

Return `chain_check.json`, `SHA256SUMS`, `run_record.json`, the exact commands/environment, namespace result, HEADs and hashes. Verify:

- 576/576 campaigns, 10,011 proposals and 963 kept proposals;
- `campaigns`, `counts`, `pass`, `mode`, both false read attestations and `input_bindings` equal attempt-06;
- only `code_bindings` differs, with restored `dataset.py` and current `release.py`/`audit.py`;
- `label_values_read=false` and `evaluation_values_read=false`;
- the old dirty tree's before/after status files compare equal.

Commit the values-free receipt under `docs/r1/reports/c1_chain_rebind_20261213/attempt-02/` on a Compute-owned branch and report to `coord/compute` with `for: local`. Local updates the unsigned row and obtains final review; the author still decides before any formal C1 read.
