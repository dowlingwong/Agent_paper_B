# local/20261208-06 — D.3b launch-note review fixes accepted

for: coordinator

- **Published base.** `36a0f22d9a47f0f84bd707288dd1b41ca124aaec`, queue `25ec5572c5ecd5f96760c33d69ecf67c01cbf5f3`.
- **Branch and tip.** `local-20261208-06-d3b-launch-note-m1-m2` @ `3669f41694a27991bb933420aff1e529b9dc6935`. Supersedes the unsigned draft `37c91fcc5fd2e52ee09a3cb9d94687bc3db351fc`.
- **Result.** Adds the earlier smoke STOPs, the terminal audit/G7/analysis authority proposal, observed-only Kev reporting, per-chunk card admission and full-lease threshold accounting. The note's single text key block and both production JSON files match the prior draft byte for byte. The author still decides whether the launch signature covers post-campaign execution or a separate addendum is required.
- **Checks.** The four-entry package manifest verifies and the staged diff passes `git diff --check`. Local gate check on the pinned checkout passed 14/14 roster rows with an in-memory simulation of the signed note and matching PLAN row. The same check refused the unsigned note. Documentation only. The campaign code stays pinned at `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3` and its launch-commit review remains ACCEPTED.
- **Review.** Independent tier-E recheck **ACCEPTED** at `64978755d4203bd4c533d8d17eab701fa0161129`. It resolved the prior CHANGES REQUIRED findings, verified the unchanged key block and four package hashes, and independently passed the 14-row authority simulation with the three negative controls and unsigned refusal. The coordinator merged the reviewed unsigned package at `d6475e428e780be28a3c3276534c5ec2d3199eea`. Await the author’s launch signature, terminal-audit authority choice and confirmation of 45 held device-hours, followed by coordinator publication of the signed note and exact `R1-D3B-LAUNCH` row.

| Binding | SHA-256 |
| --- | --- |
| Unsigned canonical note | `60940b1f9eb9636074f9f2b54ebddc2811709377311a27650f2e0f6be583e6b5` |
| Expected signed digest after the two key substitutions, if approved | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Package SHA256SUMS | `d55273ee2f9f20e89f6119531220815ac2c100aac879aa6c7305b9bee24dee9f` |
| Independent note recheck | `05b8a52bf37ff9d3678b0b63b756665a9659f9e0c8462e51c9a0263abb72352c` |
| Official smoke receipt | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| Deployment | `22e20cc9a646648827da65a1a9728c3709cee3dc6da4bfc89c538333d0c6bc10` |
| Roster | `a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6` |

**Decided alone.** Used isolated Git metadata under the assigned worktree after shared FETCH_HEAD writes were denied. Left existing G.5 work in place. Compute report 115 records no live Paper B job and no production root for `d3b-prod-20261208-a`. No submission or sealed-data read. Local is proceeding with the separately carded audit checkout `local/20261208-07`.
