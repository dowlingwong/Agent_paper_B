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
| Chain runner | `r1/scripts/c1_chain_check_run.py` | `5351b9413c960baa95a5014c7403912c463ad5c3a3d3bdf49fcdb9bb3e43d33d` | tracked at pin |
| Published PLAN consumed by sweep-1 replay | `docs/r1/PLAN.md` | attempt-06 `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca`; pin/current `99341e1b7452f4c892d303b18bebb2ed60093c60954206e6b793605c3373e945`; consumed `R1-SWEEP1-CLASSIFY` row identical | tracked at pin; verified against live `origin/main` |
| Sweep-1 authorization | `docs/r1/authorizations/c3_sweep1_20261027.md` | `563374f6b0a8369cadc7739878725362a89ec28e3774bf1b69859cc0076797cd` | tracked at pin; consumed by `evidence_classification` |
| Sweep-1 table | `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table` | build `c14a68aec5ce8e408923930b63ba057503f14bd82b6e1f077879c3deb03a48ee`; configs `b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df`; proposals `b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4` | external, read-only |
| Sweep-2 table | `/work/dwong/s2_audit_20261122/table` | build `bbb2a95cef1edfb1e3767eb66b841c54626235b1e3b719529e4b53f37d3dda92`; configs `de6d63b5e06e541d97dcb2455f75c27649c6b3698e2a7ab4d7193868f1ab0f4d`; proposals `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` | external, read-only |
| Sweep-1 train/dev receipt | `/work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/traindev/RECEIPT.json` | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` | external, read-only |
| Sweep-2 train/dev receipt | `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/traindev/RECEIPT.json` | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` | external, read-only |
| Sweep-1 index | `results/r1/pilot/C3_sweep_index_20261028T033315Z.json` | `812468e26c0901a6cb5b3241f44a46fd4d1d2e498d172b76d63b1e91f6d835ab` | tracked data; copy byte-for-byte |
| Sweep-1 classification | `results/r1/evidence/C3_sweep_classification_20261028.json` | `bb6d891c499f0fc187726ed7c8c1e1bce107a029b9106ccb95115989c0c0f1dc` | tracked data; copy byte-for-byte |
| Sweep-1 append-only classified tree | `results/r1/evidence/C3_sweep_append_only_summary_20261027T154834Z/` | manifest `f18f8a8b47ba17dc1da9e875d500831d6d0d03c69aa7d12b216444aeff1af98f`; 144 root records + 144 root ledgers; every file checked against original commit `224c2483b09d5e8798b36075785446ac06a87cf6` | tracked at pin; consumed by sweep-1 replay |
| Sweep-1 none classified tree | `results/r1/evidence/C3_sweep_none_20261027T224356Z/` | manifest `5053067331676e1aaefb0c757cac47ec82200ad124ff81f3d2ae074cf197d440`; 144 root records + 144 root ledgers; every file checked against original commit `259722cfe4d12b7025f9818299d70c45634e0586` | tracked at pin; consumed by sweep-1 replay |
| Noise summary | `results/r1/noise/D28_REPAIR_20261027/summary.json` | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` | tracked data; copy byte-for-byte |
| Sweep-2 authorization binding | `docs/r1/authorizations/c3_sweep2_20261119.md` | `349e502b40b75a02b372cf495e78980145ede7c883f7868cc6228e9daa27e86a` | tracked at pin; bound by the sweep-2 index |
| Sweep-2 collection counts | `docs/r1/reports/sweep2_20261116/sweep2_report_20261121/collection_counts.json` | `3e29382b4d31cef54b92d0cf77a0819b5dedda92aedd528b708f5030b88b6ec7` | tracked at pin; consumed by `sweep2_batch.verify` |
| Sweep-2 batch/index | `results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/` | index `b4697c496ca00659b8768afad238ae1bd20e1335597dd6a69cfdc1a23b7460b4`; `EXTRACT.json`, 16 chunk manifests, two derived mode manifests and all listed files verified by `sweep2_batch.verify` | **inside dirty tree's untracked evidence dir**; copy read-only |
| Root ledgers | exact paths named by the two indexes after sweep-1 classification remap | 288 sweep-1 + 288 sweep-2 = **576**; every SHA-256 must equal attempt-06 `input_bindings.<source>.ledgers` | copy only the exact files; any under untracked evidence dirs are read from there without writing |
| Original receipt | `docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json` | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` | tracked comparison record |
| Original run record | `docs/r1/reports/c1_chain_check_20261210/attempt-06/run_record.json` | `f0d059917281e364d8e79784e8d6ffa32311a84e3544d04c1b58fb39d76a29cd` | tracked comparison record |
| Harness | `/work/dwong/paperb/src/autoresearch_harness` | commit `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`; tracked-clean | external, read-only; must match attempt-06 |

Attempt-06 counted 288 campaigns / 4,999 proposals / 407 kept in sweep 1 and 288 campaigns / 5,012
proposals / 556 kept in sweep 2 (576 / 10,011 / 963 total). The three `C3_audit_EVIDENCE_*` directories and
three `.pid` files are **not** copied wholesale. The modified old `docs/r1/PLAN.md` is not copied; the new
checkout supplies the published PLAN bytes. The sweep-1 classified trees, root records, manifests and
ledgers are tracked at the pin and are verified there against their original sweep commits. The staging
script below copies only the named metadata, the untracked sweep-2 batch and the exact ledger set.

### Consumed authority drift and expected receipt differences

The 10 Dec attempt-06 recorded data-root HEAD `3522e59bf52e738c92981a1ffde67527059f071b`, its
`origin/main` `136976010589d2005829c740a9dbfc9149bbd21e`, published PLAN SHA-256
`4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca`, and harness
`a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`. The replacement pin and current published main
(`28fdef104daaacc4d9dbd919e8ead3bf230672d2`) have PLAN SHA-256
`99341e1b7452f4c892d303b18bebb2ed60093c60954206e6b793605c3373e945`.

**PLAN is a consumed input, not merely context.** The sweep-1 compatibility replay runs the pinned
`ab79b4ce0e427d09e5d5b718e98882c8fbcb6e74` builder, whose `evidence_classification` reads
`docs/r1/PLAN.md` and verifies it against live `origin/main`. The full PLAN diff from attempt-06 to the
pin/current main is additive-only (115 additions, 0 deletions); the single consumed
`| R1-SWEEP1-CLASSIFY ...` row is byte-identical, and the referenced authorization hash remains
`563374f6b0a8369cadc7739878725362a89ec28e3774bf1b69859cc0076797cd`. The staging check below compares
that row directly and then runs `evidence_classification`, which verifies the published PLAN,
authorization, index, sidecar, both classified manifests and every classified-tree blob. A changed
consumed row, stale `origin/main`, missing original blob or any other classification failure is a STOP.
The harness commit must still match attempt-06 exactly.

Two receipt differences are expected and must be checked explicitly rather than described as "only
`code_bindings` differs":

- `code_bindings.release` is `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc`
  and `code_bindings.audit` is `efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286`;
  every other code binding is identical to attempt-06.
- `input_bindings.sweep1.ledger_git_bindings.<campaign>.commit` is the new paper-root HEAD
  `63824c96380b4771e7bde3bff45a56aa063539bb`, because the ledger blobs are bound to the checkout HEAD.
  The original was `3522e59bf52e738c92981a1ffde67527059f071b`. Every `blob_sha1` and ledger `sha256`
  must remain identical; the pin is a descendant of the original data-root commit and changes none of
  the indexed ledger paths.

## 3. Stage a new clean checkout (host commands)

Use fresh paths; nothing below deletes or rewrites an earlier attempt.

```bash
set -euo pipefail
OLD=/work/dwong/s2_audit_20261122/paper
NEW=/work/dwong/c1_chain_rebind_20261213/paper-attempt-02
PIN=63824c96380b4771e7bde3bff45a56aa063539bb
OUT=/work/dwong/c1_chain_rebind_20261213/attempt-02
HARNESS=/work/dwong/paperb/src/autoresearch_harness
test ! -e "$NEW"
test ! -e "$OUT"
git --no-optional-locks -C "$OLD" status --porcelain > /work/dwong/c1_chain_rebind_20261213/dirty-before.txt
git clone --no-hardlinks https://github.com/dowlingwong/Agent_paper_B.git "$NEW"
git -C "$NEW" fetch origin local-20261213-03-c1-chain-rebind
git -C "$NEW" checkout --detach "$PIN"
test "$(git -C "$NEW" rev-parse HEAD)" = "$PIN"
test "$(sha256sum "$NEW/docs/r1/reports/c1_chain_check_20261210/binding-r9.json" | cut -d' ' -f1)" = \
  "d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f"
test "$(sha256sum "$NEW/docs/r1/PLAN.md" | cut -d' ' -f1)" = \
  "99341e1b7452f4c892d303b18bebb2ed60093c60954206e6b793605c3373e945"
git -C "$NEW" rev-parse origin/main > /work/dwong/c1_chain_rebind_20261213/new-origin-main.txt
test "$(git -C "$HARNESS" rev-parse HEAD)" = "a3fedbbd44309b3fdf99d853ad841b9ec2c299e2"
test -z "$(git --no-optional-locks -C "$HARNESS" status --porcelain --untracked-files=no)"
```

Record the actual `new-origin-main.txt`; it is compared with live `origin/main` by
`evidence_classification` because PLAN is a consumed sweep-1 replay authority input. A different harness
commit or tracked-dirty harness is a STOP, not a substitution.

## 4. Copy and verify only the exact label-free inputs

Run from the new checkout. This reads the old tree and writes only `$NEW`; it does not invoke the chain check.

```bash
set -euo pipefail
cd /work/dwong/c1_chain_rebind_20261213/paper-attempt-02
PYTHONPATH="$PWD" /ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B - <<'PY'
import hashlib, json, os, shutil, subprocess
from pathlib import Path
from r1.c3 import c1_rates as C
from r1.c3 import dataset as D

old = Path("/work/dwong/s2_audit_20261122/paper")
new = Path.cwd()
binding = C.load_binding(new / "docs/r1/reports/c1_chain_check_20261210/binding-r9.json")
receipt = json.loads((new / "docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json").read_text())

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def classification_row(text):
    rows = [line for line in text.splitlines() if line.startswith("| R1-SWEEP1-CLASSIFY ")]
    assert len(rows) == 1
    return rows[0]

old_plan = subprocess.check_output(
    ["git", "-C", str(new), "show", "136976010589d2005829c740a9dbfc9149bbd21e:docs/r1/PLAN.md"],
    text=True,
)
assert classification_row(old_plan) == classification_row((new / "docs/r1/PLAN.md").read_text())
D.evidence_classification(
    new / "results/r1/pilot/C3_sweep_index_20261028T033315Z.json",
    new,
    new / "results/r1/evidence/C3_sweep_classification_20261028.json",
)
assert sha(new / C.sweep2_batch.COLLECTION_COUNTS_PUBLISHED) == C.sweep2_batch.COLLECTION_COUNTS_SHA256
assert sha(new / C.sweep2_batch.AUTHORIZATION["path"]) == C.sweep2_batch.AUTHORIZATION["sha256"]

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

expected_tables = {
    "sweep1": {
        "build.json": "c14a68aec5ce8e408923930b63ba057503f14bd82b6e1f077879c3deb03a48ee",
        "configs.json": "b585b72758668a17c65b842c204e3c08253ee6c7af92c34c9a8bc8b4a53882df",
        "proposals.jsonl": "b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4",
    },
    "sweep2": {
        "build.json": "bbb2a95cef1edfb1e3767eb66b841c54626235b1e3b719529e4b53f37d3dda92",
        "configs.json": "de6d63b5e06e541d97dcb2455f75c27649c6b3698e2a7ab4d7193868f1ab0f4d",
        "proposals.jsonl": "379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9",
    },
}
for source, files in expected_tables.items():
    table = Path(binding.sources[source]["table_dir"])
    for name, expected_hash in files.items():
        assert sha(table / name) == expected_hash, (source, name)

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
print(json.dumps({"ledgers": 576, "sweep1_classification_verified": True,
                  "consumed_plan_row_identical": True, "sweep2_counts_verified": True,
                  "label_values_read": False, "evaluation_values_read": False}))
PY
test -z "$(git diff --name-only)"
test -z "$(git diff --cached --name-only)"
git --no-optional-locks -C /work/dwong/s2_audit_20261122/paper status --porcelain > /work/dwong/c1_chain_rebind_20261213/dirty-after-staging.txt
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
export OLD NEW OUT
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
git --no-optional-locks -C /work/dwong/s2_audit_20261122/paper status --porcelain > /work/dwong/c1_chain_rebind_20261213/dirty-after-run.txt
cmp /work/dwong/c1_chain_rebind_20261213/dirty-before.txt /work/dwong/c1_chain_rebind_20261213/dirty-after-run.txt
```

`export OLD NEW OUT` is required: the quoted heredoc runs in a child `bash`, which otherwise does not inherit
the parent shell's non-exported variables. The child fails closed on an unbound variable before any mount.

The namespace is read-only for the code/data checkout; the only write is the new `$OUT` directory. The old tree's status must remain byte-identical after the run.

## 6. Required return and like-for-like acceptance

Return `chain_check.json`, `SHA256SUMS`, `run_record.json`, the exact commands/environment, namespace result,
HEADs, `new-origin-main.txt`, the pin/current PLAN hashes, harness HEAD/status and hashes. Verify:

- 576/576 campaigns, 10,011 proposals and 963 kept proposals, with the per-source counts in §2;
- `schema`, `campaigns`, `counts`, `pass`, `mode="exact"` and both false read attestations equal attempt-06;
- `input_bindings` equal attempt-06 after normalizing **only** each sweep-1
  `ledger_git_bindings.<campaign>.commit` from the original data-root HEAD to the new pin; every
  `blob_sha1` and ledger `sha256` remains identical;
- `code_bindings` differ only in the exact `release.py` and `audit.py` hashes listed in §2;
- the harness is exactly `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` and tracked-clean;
- the consumed `R1-SWEEP1-CLASSIFY` PLAN row is byte-identical to attempt-06, `evidence_classification`
  passes against live `origin/main`, the sweep-1 authorization hash is unchanged, and the sweep-2
  collection-count and authorization hashes match;
- the PLAN authority drift is recorded, and no `analyze` command was invoked;
- `label_values_read=false` and `evaluation_values_read=false`;
- the old dirty tree's before/after status files compare equal.

Run this values-free comparison before returning the receipt:

```bash
set -euo pipefail
NEW=/work/dwong/c1_chain_rebind_20261213/paper-attempt-02
OUT=/work/dwong/c1_chain_rebind_20261213/attempt-02
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 - \
  "$NEW/docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json" \
  "$OUT/chain_check.json" "$OUT/run_record.json" <<'PY'
import copy, json, sys
from pathlib import Path

old = json.loads(Path(sys.argv[1]).read_text())
new = json.loads(Path(sys.argv[2]).read_text())
run = json.loads(Path(sys.argv[3]).read_text())
for key in ("schema", "campaigns", "counts", "pass", "mode", "label_values_read", "evaluation_values_read"):
    assert old[key] == new[key], key
assert new["counts"]["campaigns"] == 576
assert new["counts"]["proposals"] == 10011
assert new["counts"]["kept_proposals"] == 963
assert new["label_values_read"] is False and new["evaluation_values_read"] is False

old_inputs = copy.deepcopy(old["input_bindings"])
new_inputs = copy.deepcopy(new["input_bindings"])
for inputs, head in ((old_inputs, "3522e59bf52e738c92981a1ffde67527059f071b"),
                     (new_inputs, "63824c96380b4771e7bde3bff45a56aa063539bb")):
    bindings = inputs["sweep1"]["ledger_git_bindings"]
    assert len(bindings) == 288
    for row in bindings.values():
        assert row["commit"] == head
        row["commit"] = "paper_head"
assert old_inputs == new_inputs

expected_code = dict(old["code_bindings"])
expected_code["release"] = "df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc"
expected_code["audit"] = "efab80b206ad34329d6160f07d2a51df7beb880686e2794cbee2a3d53209e286"
assert new["code_bindings"] == expected_code
assert run["label_values_read"] is False and run["evaluation_values_read"] is False
print(json.dumps({"comparison": "PASS", "campaigns": 576, "proposals": 10011, "kept": 963}))
PY
```

Commit the values-free receipt under `docs/r1/reports/c1_chain_rebind_20261213/attempt-02/` on a Compute-owned
branch and report to `coord/compute` with `for: local`. Local updates the unsigned row and obtains final review;
the author still decides before any formal C1 read.
