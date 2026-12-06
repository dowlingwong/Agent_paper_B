# P.4 phase 2 data, training grid and final Ada preflight

Task `local/20261206-12`. Proposed code pin `a951e25c430c5626786829f87417dbf76c32fe60`.
The companion `DATA_SPEC.json` is bound to this published caller and has SHA-256
`a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb`.
It uses proposed canonical paths below `/data1/zli538/paperb_p4_phase2_20261206/inputs` on Ada.
Compute must attest those paths and stage the exact three receipt bytes before the final metadata preflight.
An alternate path or later code pin requires a newly reviewed spec and matching final preflight. [Runbook][runbook]

## Source bindings

| Source | Released train / dev labels | Binding |
|---|---:|---|
| Sweep 1 | 593 / 276 | Use the released receipt and FEAT-ONE v3 re-derived proposals, with the original configs and frozen sweep-1 index identity. The v3 build digest comes from the independently accepted A3 record. [Receipt][s1] · [FEAT-ONE][identity] · [Build][a3] |
| Sweep 2 | 850 / 422 | Use the v2 release receipt and its completion-bound table, configs, build and index hashes. [Receipt][s2] |
| G.5 | 487 / 216 | Use the private train/dev receipt and the proposal and build digests from its reviewed public summary. Verify S9 v2, the signed tail amendment, the signed `neg_inf` reading and the eight admitted nodes. The phase-2 caller decodes the wire representation after verifying file pins. [Summary][g5] · [Signed readings][reading] |

The final metadata preflight needs only the canonical `<release_root>/<source>/traindev/RECEIPT.json`
files. Stage the G.5 receipt through the authorized data route. Leave label partition bodies and
evaluation files out of the preflight staging area. Table/index bytes are part of the future build
binding. For their later staging, Compute verifies the exact paths, SHA-256 and provenance against
the spec and the source receipts. [Release ledger][ledger] · [Receipt checks][runbook]

## Proposed fit and calibration roster

- **Full population.** Four operationally qualified phase-1 bases, `kev-0.8b`, `kev-4b`,
  `qwen3.5-0.8b-base` and `qwen3.5-4b-base`, crossed with pooled (both T0 sweeps + G.5)
  and sweep2_only (sweep 2 + G.5), rates `1e-5`, `3e-5`, `1e-4` and seeds 0, 1, 2.
  The resulting 72 jobs provide the Kev candidates and the two secondary Qwen controls.
- **Fold populations.** The two Kev bases repeat both variants and the nine rate/seed combinations
  for the seven primary T0 held-out nodes (`digits_mlp`, `openml_breast_w`, `openml_climate`,
  `openml_credit_approval`, `openml_ionosphere`, `openml_sonar`, `tabular_mlp`) and the two supplied
  T1 held-out suites (`MLAgentBench`, `MLGym`). That is 324 candidate fold jobs. Exclude each
  held-out population from its own train, selection and calibration. The empty `autoresearch`
  suite has no fit input under the signed roster. The preregistered leave-one-suite-out test
  report would STOP under R1-BX-D8-CONFIRM-V31. Keep the computable fold jobs as proposed
  freeze entries and disclose the downstream STOP with the stage decision. [Preregistration][prereg]
- **Learning curves.** The existing 250/500/1,000/2,000 points apply only below each exact full
  training population size. Use the selected rate and the same three seeds at eligible points.
  On the released-label sizing proxy, both variants admit 250/500/1,000, for 72 additional jobs.
  A 2,000-row point depends on the later actual manifest. The full-training point comes from
  the grid above. [Phase-2 proposal][older-note] · [Runbook][runbook]

Use the reviewed belief-only RPS+CE, rank-16 LoRA, effective batch 16 (micro-batch 8),
4B checkpointing on and 0.8B off, and PRE-SELECT's uncalibrated equal-node dev RPS skill.
Respect common PRE-DUP dev eligibility, phase-2 twin weights, fixed T1 soft-target laws and the
signed T1 prompt. Freeze temperature after selection on the declared non-inert dev population.
Every fit and calibration reports counts, RPS skill, NLL, all-bins and top-1 ECE, PIT, width ratio,
missingness and provenance by the required strata. The missing suite appears in the scope record.
[Preregistration][prereg] · [Phase-2 proposal][older-note]

## Cost on the receipted roster

The sizing proxy uses 1,930 pooled and 1,337 sweep2_only released train labels, a five-epoch
planning maximum, and `5 × ceil(rows / 16)` steps (605 / 420). Use the full-population step count
for each fold until its actual manifest reports the smaller roster. Using the phase-1 steady
rates 1.16/5.58 s for Kev 0.8B/4B and 1.17/5.80 s for Qwen 0.8B/4B gives the following sizing.

| Lane | Jobs | Step GPU-h |
|---|---:|---:|
| Full grid | 72 | 35.13 |
| Nine nonempty folds | 324 | 155.44 |
| Three eligible learning points per variant in proxy | 72 | 12.68 |
| Total | 468 | 203.25 |

The same provisional 25% allowance for load, dev scoring, calibration and seals gives **254.07 GPU-h**.
This estimate uses release counts as a proxy for post-filter SFT rows. Inert targets, duplicate
handling, exact fold sizes, prompt lengths and timing can change the bill. Re-estimate from the
actual eligible roster and Ada timing, show device-hours and occupancy separately, and propose the
stage reporting threshold with the note. [Phase-1 timing][timing] · [Previous sizing][runbook]

## Compute preflight handoff

After the coordinator cards the host check, reconcile existing P.4 sessions, jobs and leases.
Use a fresh Engineering capture and the reviewed Ada preflight wrapper. It pins `PAPER`, `CODE`,
the signed-phase Track P Python and harness `897d83c8efa364ec2fdd37288241cc42e01d7274`, checks
host/card/lease, and uses the publication origin. Set `SPEC` to the exact companion file in the
published package checkout and replace the old empty-spec call with this final call inside the
leased wrapper. The pinned **caller** checkout can be a separate worktree from the package checkout.

```bash
set -euo pipefail
test "$CODE" = a951e25c430c5626786829f87417dbf76c32fe60
test "$(git -C "$PAPER" rev-parse HEAD)" = "$CODE"
test "$(sha256sum "$SPEC" | cut -d ' ' -f1)" = a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb
cd "$PAPER"
PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -m r1.c3.train.p4_phase2 sft-data \
  --spec "$SPEC" --preflight >"$CAP/final-preflight.json" 2>"$CAP/final-preflight.stderr"
```

Require exit 0, empty stderr, `opened_label_files: 0`, exact `spec_sha256` and
`paper_commit`, three matching receipt probes, both T1 publication flags true, the bound
tail amendment digest and a reviewed additions-only guard matrix on the exact caller
after `neg_inf` integration. Report runtime SHA, GPU and lease and the digest from the final
preflight JSON. Confirm the combined prompt/token and memory bounds via existing metadata or
an explicitly scoped synthetic sizing probe. Production token counts and final fit times
come from the signed data-build/training path. The current published SFT builder, loader and
per-suite reporter are available. The phase-2 training launcher must wire the weighted
loader, fit grid and per-suite reporting and pass its own review before the launch spec can be signed.
[Final preflight procedure][runbook] · [Unsigned stage note][note]

[runbook]: ../../runbooks/P4_PHASE2_LABEL_FREE_PREFLIGHT_20261130.md
[s1]: ../../reports/release_20261122/RECEIPT_sweep1_traindev.json
[identity]: ../../reports/arms_a3_20261123/feat_one_identity.json
[a3]: ../../reports/arms_a3_20261123/A3_RUN_20261123.md
[s2]: ../../reports/release_20261122/RECEIPT_sweep2_traindev_v2.json
[g5]: ../../reports/t1_traindev_neg_inf_20261206/summary.json
[reading]: ../../authorizations/T1_G5_READINGS_AMENDMENT_20261206.md
[ledger]: https://github.com/dowlingwong/Agent_paper_B/blob/ef7d838695877e81aca7ed47e45c433cdfc3c268/docs/r1/reports/T1_TRAINDEV_RELEASE_LEDGER_20261206.md
[prereg]: ../../authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md
[older-note]: ../../authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261130.md
[timing]: ../../reports/trackp_p4_p5_timing_20261128/P4_P5_TIMING_20261128.md
[note]: ../../authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261206.md
