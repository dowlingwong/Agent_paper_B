# Independent tier-E review of the T1 train/dev production driver

Task: `local/20261206-08`  
Code-Commit: `54fb1058c563963a5f2added62748d872cddad37`  
Published base: `03f9b24792d5ef7d2b42c35e9f53f2cab61cc4b4`  
Reviewer: independent Codex review agent, 6 December 2026  
Verdict: ACCEPTED

The exact production package uses the signed 4 December release cells and
the separately published S8 readings amendment, accepted synthetic C15
coverage, and carried-forward label-free coverage. The complete-diff guard
against `7adb9b4b` compares the two new development-only modules at their
reviewed integration commit and covers the signed spec exceptions by
individual digests. The driver invokes the corrected direct assembly CLI
and release CLI for train/dev only. Both run in one clean checkout at the
full coordinator-card commit, which must equal fetched `origin/main`.
The signed authority bytes are identical to the published base.

The two reader metadata snapshots cover the main and Titanic runs and the
exit trap attempts the second snapshot on both success and failure after
the first snapshot. The driver uses a fresh, mode-0700 attempt directory
and keeps assembly, release and exception output private. The sanitized
summary validates the signed release row, eight-node roster, Titanic-only
addendum, `neg_inf` amendment, verified completion and build hashes, and
train/dev-only output hash and counts. The initial candidate
`d67e6a0a` used Bash AND-lists for the fresh checkout guards. This could
allow an existing empty checkout under `set -e`. The reviewed tip replaces
the lists with fail-closed standalone tests and requires the exact published
SHA on the production command line.

## Independent checks

- Extracted the four exact blobs from the reviewed commit. Ran `bash -n`
  and checked the README, driver and manifest against the signed package,
  C15 production delta, accepted coverage review, prior driver and released
  receipt implementation.
- Ran the full `--preflight` against a separate clean checkout at the
  published base, using local Git object storage for the two original
  harness commits. Both authority cells, all manifest entries, the imports,
  and all eight canonical node-spec checks passed. Log SHA-256
  `dd0201dbdff8b8c58f0ab616e1509b3c4039f9155db28cb70428a757793f7dc6`.
- An untracked worktree canary refused before the authority check. A
  malformed production pin refused during argument parsing.
- Generated-only probes verified present and absent reader log snapshots,
  hash/length/count extraction without log content, receipt summary without
  per-kind counts or label values, and refusal when the fixture receipt
  claimed one evaluation row.

## Reviewed bytes

| File | SHA-256 |
| --- | --- |
| `run.sh` | `733c7e088e63e07bd0c69a3b9ceb705971df71d117baaac839fa6e622d2dc5c8` |
| `check.py` | `671448ede187cb9980c1105273f6133f804d3a552658353f24cfd5aec212cfc4` |
| `inputs.sha256` | `f3c3777153552cc369e7f40db4f4a4582dcf7de54094bb075df9ffcfaa89c5e1` |
| `README.md` | `bab91ce0a20086241a6a7db022d36997c1d550aa0d1960e1cf1231104ac8e4ed` |

The accepted C15 coverage review records a historical missing ignored log.
This review bound the independently accepted receipt, manifest copy and
coverage review. The separate Local full-suite comparison and coordinator
publication and dispatch still apply. The actual host, attested interpreter,
and live seal and job administration checks belong to that Compute card.
The review ran on the Mac and touched no production seal or release storage.
