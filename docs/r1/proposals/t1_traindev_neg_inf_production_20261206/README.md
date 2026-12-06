# T1 train/dev production driver for the signed `neg_inf` reading

Task `local/20261206-08`. Published review base `03f9b24792d5ef7d2b42c35e9f53f2cab61cc4b4`.
This is the production package for coordinator and independent tier-E review.
A dedicated coordinator Compute card and the reviewed package on published
`main` are required for use on TASL-2.

## Authority and scope

The driver uses the three signed 4 December T1 cells and the 6 December
R1-G5-S8-READINGS-AMENDMENT and R1-G5-P11-C15-NEG-INF cells. It carries
forward the original C15 label-free roster and canary and uses the new
synthetic coverage accepted at `91523c9471ee1f6003be2d375230d735f453eb69`.
The coverage review records the missing ignored log on that historical
commit. The reviewer's independent rerun and the committed coverage receipt
bind the substantive result.

The driver verifies the exact signed package, the accepted coverage manifest
copy and all nine candidate hashes, the original and new authority, the
signed main and addendum input digests, the eight canonical node-spec digests,
and the matching G.1b copies. The C15 executable-diff base is `7adb9b4b`.
The two development-only Qwen4 and Kev modules added under `r1/c3/train/` by
`03f9b247` are compared byte-for-byte to that merge. All other C15 paths
are compared to the executable base, with the five signed specs checked at
their separate hashes.

The single production attempt assembles stage `traindev` from the main
spec and Titanic. It runs release integrity in the same published checkout
using the signed amendment. R1-G5-S13-DISPOSITION applies. In the release
ledger, carry the four excluded-node STOPs, node-8 exposure, and S13 CPU-lease
deviation from the 4 December package. The private intermediate and raw
diagnostics stay on TASL-2. The receipt summary exposes binding hashes and
split totals only.

## TASL-2 handoff

The coordinator confirms the package bytes against the independent review
and identifies the published revision on the Compute card. Compute checks
for an existing job, session and run directory for
`t1-traindev-release-20261206-neg-inf-a1`, and compares the recorded seal
inputs and attested environment per the 4 December package. After those
checks pass, use the following command as `dowling` on TASL-2. The two
target paths are fresh for this attempt.

```bash
set -euo pipefail
: "${PUBLISHED:?Set PUBLISHED to the exact published SHA from the Compute card}"
checkout=/home/dowling/r1_tracks/t1_tasl/release-checkout-20261206-neg-inf-a1
driver=/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261206-neg-inf-a1
test ! -e "$checkout"
test ! -L "$checkout"
test ! -e "$driver"
test ! -L "$driver"
umask 077
git clone --single-branch --branch main https://github.com/dowlingwong/Agent_paper_B.git "$checkout"
cd "$checkout"
test "$(git rev-parse HEAD)" = "$PUBLISHED"
bash docs/r1/proposals/t1_traindev_neg_inf_production_20261206/run.sh --run "$PUBLISHED"
```

Record the attempt ID, checkout SHA and any scheduler or detached-session ID
before leaving the host. A refusal preserves the private attempt and is
reported with sanitized status. Confirm `readers-before.json` and
`readers-after.json` for both runs, including absence if a reader log does
not yet exist, and report hashes, byte lengths and line counts. A preflight
STOP happens before reader-log capture and before assembly. Keep the
reader logs, receipt, raw command output, label blocks, and STOP text private.
After a successful run, pass the private receipt only to authorized consumers
under its exact SHA-256. Independently review the sanitized receipt record
before coordinator publication. Force-add any sanitized capture ignored by
Git, including any `*.log`, and check the report manifest against a clean
checkout of the committed tree. The only process output from the attempt
body is its exit status.

## Inert verification

`bash run.sh --preflight PAPER PY LOCAL_HARNESS` runs the same metadata
preflight from a clean published checkout. The local harness object store
supplies only the original signed commit and path for each `git show`;
TASL-2 uses the harness locations bound in the specs. The inert mode checks
the actual CLI entry points with `--help`. It exits before it touches a
production path or enters the assembly and release commands. The production
host identity and its attested Python version are checked by `--run`.
