# STOP — T1 train/dev release rerun (`compute/20261205-04`)

**Result: STOP at the published assembly's signed `t1_table_readings` gate. No release receipt,
no table output, no sealed outcome decoded, returned or released.** The assembly refused because
the signed G.5 main note fixes `campaign-divergent delta_hat: refuse`, and five of the seven
supplied main nodes contain at least one campaign-divergent proposal. Under `refuse` the frozen
assembly stops instead of tabling or excluding them. Choosing `neg_inf` or `leave_out` changes the
signed reading and is a Level 2 author decision; Compute did not choose it and did not adjust the
package.

| Item | Value |
|---|---|
| Task | `compute/20261205-04` — T1 train/dev release rerun on TASL-2 (step 2 of `compute/20261205-03`) |
| Card | `tasks/compute/20261205-04-t1-release-rerun.md` on `origin/coord/coordinator` `6938c5ac5` |
| Published base | `origin/main` `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b` |
| Checkout | `/home/dowling/r1_tracks/t1_tasl/release-checkout-ab10e2dc` (fresh clone at the base; clean tracked tree) |
| Interpreter | `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python`, Python 3.12.16 |
| Environment freeze | `sweep2/g1b/env/torch312.freeze.txt` sha256 `d2e70fe45ce8db8dcf478c28a89a4d3c40fe448edd83b834c0eb8cd63ad09a42` |
| Driver dirs (private, preserved) | `/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261205-ab10e2dc` (a1) and `...-a2` (a2) |
| Attempt window | a1 `2026-12-05T22:21:24Z` → `22:21:26Z`; a2 `2026-12-05T22:22:06Z` → `22:22:09Z` |

## What passed before the refusal

Attempt **a2** ran the full corrected post-publication preflight, then the metadata preflight, then
the assembly:

- `git rev-parse HEAD` = `git rev-parse origin/main` = `ab10e2dc…`; no tracked changes.
- Signed release package `docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md`
  sha256 `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` (unchanged).
- C15 candidate manifest `docs/r1/reports/g5_p11_c15_recoverage_20261205/candidate-code.sha256`
  sha256 `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344`; all seven listed
  executable hashes verified.
- Corrected executable-diff preflight against base `a481d13c239b778ece63e638fc24a8195c9aaca2`
  (with the five published spec exclusions): clean.
- Exact sealed-reader authority unique and hashing to
  `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e`; train/dev row
  `R1-T1-LABELS-UNSEAL`, `decision_sha256`
  `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18`; split v2
  `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`; tails amendment
  `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d`; test not released.
- Spec and note hashes match the reviewed ledger: main spec `7dcc5815…dfaa4e`, main note
  `4000c1db…b4f59`, Titanic addendum `2b68a4f4…f50ad5b`, and all four addendum notes.
- **Node-spec metadata preflight (canonical digest): 8/8 PASS** —
  `mlab_cifar10`, `mlab_imdb`, `mlab_ogbn_arxiv`, `mlgym_breakout_minatar`, `mlgym_cifar10`,
  `mlgym_fmnist`, `mlgym_houseprice`, `mlgym_titanic`; roster size 8.

## The refusal

The assembly reached Block 2 and stopped at its signed-reading gate before any access-logged
outcome read. The signed main note line ends `campaign-divergent delta_hat: refuse`; the frozen
assembly therefore refuses when a campaign ledger contains a `discarded_divergent` proposal. The
raw STOP text is kept private in the attempt record; this record carries only sanitized status and
metadata.

No table, `evidence/`, `release/`, `label_block.traindev.jsonl` or `RECEIPT.json` was written.
`work/` contains only `assembly.log` (217 bytes, sha256
`34472bc2d095895fa6eed472058b802f5cdcad026d174ce71e702f42eb08b32d`), which is not published.

**Sealed access:** `runs/c3_t1_labels_20261128/_access_log.jsonl` is unchanged — 14,927 bytes,
mtime `2026-12-01T18:29`, sha256
`e963a896e01e8c1cd35afdbe1f234443493f7ea98226d1149bba595b3be18d90`. No campaign, audit, label or
evaluation outcome was decoded. Only the permitted per-campaign divergence **counts** were read
from `diagnostics.json` metadata to identify the scope of the refusal.

## Campaign-divergent counts (metadata only)

| Run | Node | Wave | Campaign-divergent | Timed out | Proposals |
|---|---|---|---:|---:|---:|
| main | `mlab_cifar10` | wave 1 | 5 | 0 | 80 |
| main | `mlab_cifar10` | wave 2 | 7 | 0 | 160 |
| main | `mlab_imdb` | wave 1 | 0 | 0 | 80 |
| main | `mlab_imdb` | wave 2 | 0 | 0 | 160 |
| main | `mlab_ogbn_arxiv` | wave 1 | 5 | 0 | 80 |
| main | `mlab_ogbn_arxiv` | wave 2 | 15 | 0 | 160 |
| main | `mlgym_breakout_minatar` | wave 1 | 0 | 0 | 80 |
| main | `mlgym_breakout_minatar` | wave 2 | 0 | 0 | 160 |
| main | `mlgym_cifar10` | wave 1 | 4 | 0 | 80 |
| main | `mlgym_cifar10` | wave 2 | 9 | 0 | 160 |
| main | `mlgym_fmnist` | wave 1 | 0 | 0 | 80 |
| main | `mlgym_fmnist` | wave 2 | 2 | 0 | 160 |
| main | `mlgym_houseprice` | wave 1 | 4 | 0 | 80 |
| main | `mlgym_houseprice` | wave 2 | 10 | 0 | 160 |
| addendum 1 | `mlgym_titanic` | wave 1 | 0 | 0 | 80 |
| addendum 1 | `mlgym_titanic` | wave 2 | 0 | 0 | 160 |

The excluded AR control `autoresearch_fixedtokens` (wave 1) records 1 campaign-divergent
proposal; it is not in the release roster and does not enter the assembly. Five of the seven
supplied main nodes carry at least one campaign-divergent proposal; Titanic carries none. The
machine-readable copy is `divergence-counts.tsv`.

## Attempt a1 (driver failure, not an evidence attempt)

The first detached launch carried a driver bug: `T1_RELEASE_WORK` was not exported before Block 2,
so `set -u` ended the script at `mkdir` with `DRIVER_EXIT=1`. Block 1 and the metadata preflight
had passed; no work directory was created, no assembly ran and the access log stayed unchanged.
The private driver directory is preserved; `attempt-a1/` carries its driver log, run script and
status. The fixed driver is `attempt-a2/run.sh` (sha256 `194c1bdd…`), and a2 is the first evidence
attempt.

## Evidence hashes

| File | sha256 |
|---|---|
| `attempt-a2/execution.log` (driver log, sanitized metadata only) | `5e22737fd6f594e46b3653fa114866711938886a7041b2180961b7cf15fa2537` |
| `attempt-a2/run.sh` (exact fixed driver) | `194c1bddad91216fdb510e89e87d0d4872beeb123639f9264e795382ac52d477` |
| `attempt-a2/status.txt` (`DRIVER_EXIT=2`) | `0cb90c6643bc98d55917612cb5c21064d37475473159ac47ffc2a1ecca8bf72e` |
| `attempt-a1/execution.log` | `12c80c2049680c799a3ce82bed49b7b9def09d0c6eccaa400fe2c87f8d6354ec` |
| `attempt-a1/run.sh` | `1d5d25ecb6a4ec2c59195c1b752b17554193a0adb3975cc48711d1d56dfea639` |
| `attempt-a1/status.txt` (`DRIVER_EXIT=1`) | `d6887538a184a7ab94dbab6ffc72ec3e4768bca8861bb639662a1c026f0d5a54` |
| `divergence-counts.tsv` | `85653c642ddfe05d3e95501de1c88886a8a05fec895e8c21f765aff744de7ef7` |
| Private `work/assembly.log` (not committed) | `34472bc2d095895fa6eed472058b802f5cdcad026d174ce71e702f42eb08b32d` |
| Sealed access log (unchanged) | `e963a896e01e8c1cd35afdbe1f234443493f7ea98226d1149bba595b3be18d90` |
| Published main / task base | `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b` (commit) |
| Signed release package | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| C15 candidate manifest | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| Train/dev decision cell | `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18` |
| Sealed-reader cell | `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e` |
| Tails amendment | `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` |
| Split v2 | `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` |

## What was not done

- No scheduler job, no new tmux attempt beyond a1/a2, no retry, no package edit, no check relaxed,
  no file moved or deleted, no test or evaluation partition opened.
- No label, test-label, evaluation, raw-run or per-split test label-kind value was decoded, printed
  or published.
- The private driver trees and their `work/` contents remain on TASL-2.

## What happens next

1. The coordinator routes this STOP and its independent review. This is a signed-reading decision,
   not an engineering fix: the author must choose the campaign-divergent `delta_hat` rule
   (`neg_inf` — table the proposal with −∞, "never kept"; or `leave_out` — do not table it, the T0
   precedent) and publish it in the signed G.5 reading, or take another stated disposition.
2. After a signed amendment is published, Compute reruns the train/dev release in a **new** fresh
   attempt directory from the amended published base. The current attempt is consumed as a STOP and
   is not resumed.
3. Nothing about the node-spec fix, the C15 re-coverage or the 4 Dec STOP is reopened: the metadata
   lane passed 8/8 and the executable/coverage pins verified.

**Review status:** independent review requested; none claimed here. Publication to `main` is the
coordinator's.
