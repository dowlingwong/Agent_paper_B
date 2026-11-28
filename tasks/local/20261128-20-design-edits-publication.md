# local/20261128-20 — publish the author's and design agent's local edits (reconcile onto main, docs only)

Author (28 Nov): "执行同步， 整理发布 design 改动". The author's Mac checkout had 7 uncommitted files; the coordinator saved them unchanged on
`local-edits-20261128` @ `c6b11916` (parent: the old local main `ef06a65c`) and fast-forwarded main to `8ca2c86c`. Two groups:
- 26–27 Nov night: `README.md`, `canon/README.md`, `canon/agents/coordinator/SOUL.md`, `canon/agents/writer/SOUL.md` — mostly already published as
  R1-MAC-WORKFLOW-APPROVAL (`4c681af`); the writer SOUL runtime line (GPT-6.2 Sol / Codex) is not upstream.
- 28 Nov 10:36 (one write, after the design agent and the author read two papers): `canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`,
  `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` — arXiv 2610.09239 (Winner's Curse in LLM Self-Improvement Loops) and 2610.22466
  (Harness-Delta Attribution), writer+design / compute+design roles, D.3c descriptive transfer, the Paper C "value of verification" development proposal.
A trial merge onto `8ca2c86c`: PAPER_B_PLAN and PAPER_C_PLAN merge cleanly; conflicts in the other five files (upstream changed them since).
Make one docs-only unit on a branch from current main: carry every local addition that is not yet upstream; where it overlaps text published since,
keep the published text and add the local content in the right place (do not revert anything published: signed PLAN rows, R1-MANUSCRIPT-REPO,
stage approval, preflight, the dispatch procedure, today's rows). Do not change PLAN §10. Flag any local sentence that contradicts a signed row
instead of carrying it. Report a section-by-section list of what was carried, merged or dropped and why. Tier-E review. The coordinator publishes it
under the author's approval above. Priority: after any card that blocks a launch.
