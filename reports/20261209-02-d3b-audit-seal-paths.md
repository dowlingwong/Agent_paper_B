# local/20261209-02 · D.3b audit seal-path review handoff

for: coordinator

- **Task and base.** `local/20261209-02`, published base `8349f87e8cad8acfbb2b5eb644d367b313f62160`, queue `7c323a4ed3d79c9e815bda97391ff51382c8f993`. Deliverable branch `local-20261209-02-d3b-audit-seal-paths`, tip `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`.
- **Delivered for review.** Accepts one `./` prefix in D.3b source seal lookups, including the fallback accounting check during `finish`. Staging copies each original seal byte-for-byte, and digest checks bind those bytes. The source parser keeps its absolute path, traversal, normalization and duplicate checks after stripping. The path-format regression tests cover nested aliases and normalized collisions.
- **Tests.** 56 focused passes, including canonical and wrapper-form synthetic stage, audit and finish. The committed a05-style fixture was created by the original `find .` pipeline with GNU SHA-256 tooling over engineering-only files and passed `sha256sum --check --strict`. The real a03/a04/a05 wrapper sources all use that pipeline. Full-suite comparison is running on the unchanged published base from task 01.
- **Review verdict.** Pending. Route independent review of `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` per the card. The exact gate is `R1-D3B-TERMINAL-AUDIT-B`, with accepted review at `docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md`. The review contains the exact `Code-Commit:` and `Verdict: ACCEPTED` lines. Publish the new row with the reviewed commit and new review digest under the existing R1-D3B-LAUNCH delegation.
- **Next.** Compute continues `d3b-prod-20261208-a-a05` and waits for all 14 seals, completed and reviewed stage admission from [task 01](20261209-01-d3b-stage-admission.md), and publication of the new audit pin before invoking stage. The checkout handoff supersedes the executable pin from `local/20261208-07` after publication.

| Original seal-format source | Launched wrapper SHA-256 |
| --- | --- |
| a03, accepted conditions `06b350e8` | `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2` |
| a04, pre-accepted D2 deletion applied to `ce34109d`, reconstructed and matched against Compute 137 | `f683133323e208363bb3aac635c09ba156a23edc6ab7099f9b6484205bbbb3ff` |
| a05, `8886aed1`, launch `0143faf39` | `c486f28483d9978ec9236a33e33e7c56fc7c654c14d32973bee12da838589cfa` |

**Decided alone.** Traced both readers of the raw chunk seals and fixed both. Chose a fresh review path for the B row to preserve the original review bytes bound by the A row. Task 01's admission schema and original seal digests remain the handoff interface. The checkout and tests used published source, seal metadata and synthetic fixtures. Local submitted zero jobs.
