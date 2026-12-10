# A4 synthetic engineering dry-run record — 10 December 2026

**Scope.** Synthetic, label-free-fixture engineering evidence for `local/20261210-01`. No real proposal, train/dev label,
test label, evaluation value, credential, host or sealed outcome was opened. This record is not a scientific result and
does not authorize a run or release.

**Final runner split.** `local-20261210-01-a4-runner-final` contains the admission/preflight split, realistic
`/props`, no-op-only inert handling, builder-derived PRE-DUP population, signed measurement binding and host-evidence
chronology fixes. `r1/c3/release.py` is byte-identical to `origin/main` (SHA-256
`5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`). The runner-focused suite is
**78 passed, 7 skipped in 50.81 s** with LightGBM absent; the seven skips are release-lifecycle tests covered on the
separate release branch. Final branch tips and matched full-suite evidence are recorded in the `coord/local` report.

**Historical synthetic suite evidence.** The earlier synthetic focused run at `1060dc253` reported 102 passed in
155.93 s with LightGBM absent, using generated feature rows, generated train/dev soft labels and fake
transports/commands. That result is historical only: it is not a test result for the final fixed tip. A focused run at
predecessor `394d03ca1` reported 129 passed, 5 failed and 1 error; those fixture/refusal regressions were fixed at
`849aa1a5c`. A later focused run at merged tip `24046326` reported 134 passed and 1 failed; the signed-row annotation
regression was fixed at `bf1096177`, and the phrase-only bold signature-header compatibility issue was fixed at
`02461e4c`. A focused run at `d574dcb5b` then reported 136 passed and 1 failed; the E2E authorization fixture was bound
to the runtime template path/hash at `f7661efb2`. R3 then reported 137 focused passes but a pre-access ordering blocker; publication and prerequisite checks
now precede full artifact verification at `23c9acd33`, with real-path no-open refusal coverage, and have not been rerun
here. At `23c9acd33`, Python AST parsing of the changed Python files, `pyflakes`, and `git diff --check` were clean.

**Historical command.**

```text
TMPDIR=<fresh> PYTHONDONTWRITEBYTECODE=1 /Users/wongdowling/anaconda3/bin/python \
  -m pytest -q -p no:cacheprovider -rfE \
  r1/tests/test_c3_a4_freeze.py r1/tests/test_c3_a4_run.py r1/tests/test_c3_release.py
```

**R2 regression coverage added at the final fixed tip.** One shared runtime/STOP/fallback/PRE-SELECT/review-binding
contract is used by runner, checker and fixtures; the authorization draft has the checker's exact key set;
`build-inputs` requires the signed amendment before table or label access; malformed HTTP envelopes are protocol
STOPs; fallback reasons are limited to the signed allowlist; attempt 2 requires the complete prior infrastructure STOP
in `predict`, `replay` and `score`; Ada admission verifies the signed floor, measured peak, template source, verbatim
`/props` route and admission/pre-seal co-tenant count/memory; the prerequisite checker hashes but never decodes the free-text
chain report; `CHAIN_ROW` must predate the test-release row; reviews bind the exact record/code/checker/host object;
PRE-SELECT detail is schema-validated; the secondary reader derives committed authority for an explicit tier and
requires publication plus prerequisites; and the runner synthetic E2E proceeds through record assembly, host check
and bound review. The confirmation/test-release/prerequisite/secondary-read lifecycle is executed on the separate
release branch, where it has zero skips. Within-campaign duplicates are
non-inert and receive prediction/replay calls; the signed train/dev reader forbids duplicate audit labels, so they stay
outside label-gated PRE-SELECT/isotonic fitting exactly as in A3/A5.

**Verification-scope limit.** The checker verifies core source/prediction rederivation, PRE-SELECT schema, signed host
admission evidence, the signed values-free measurement receipt (path/SHA-256, runtime build, GPU and peak), full
host-evidence chronology and pinned transitive file hashes. It does not claim recursive journal semantics or call/token
accounting; that limit is explicit in the host-check `verification_scope`.

## Proposed Compute handoff and acceptance text

**`for: compute` — proposed handoff only.** This text is not a coordinator scope amendment and does not close R2-M2.
The coordinator must route it after the signed A4 amendment is published, the runner has independent acceptance,
and the matched full-suite comparison is available. The A4 run authorization is signed separately. The G.5 code-pin
supersession is not a prerequisite for this values-free preflight or for A4 prediction/calibration on the original
`release.py`; it gates only the later two-record release-code branch and the first test/evaluation release.

1. Build the immutable bundle with `a4_run build-inputs` on the bound released train/dev inputs. The command must refuse
   an absent, unsigned or mismatched amendment before opening any feature table or train/dev label block.
2. Lease one RTX 6000 Ada and start the pinned server. Run `a4_run measure` while it loads and through three fixed
   synthetic prompts at the signed cap; save the emitted `r1_c3_a4_preflight_measurement/v1` receipt and bind its
   path/SHA-256 plus admission floor in the signed authorization. Stop the measurement server. Run `admit` before the
   pinned prediction server loads; it must refuse before any attempt directory is created. Save the admission receipt,
   pin it in the lease, start the pinned server, then run the metadata-only post-load preflight. Submit values-free
   evidence showing the signed admission floor, measured peak, template digest, verbatim `/props` with
   `n_ctx`/`total_slots`, and co-tenant count/memory at admission and pre-seal. Run `admit` again before the replay server loads.
3. Run `predict`, fresh-process/fresh-server `replay`, then `score` under the exact signed authorization. Preserve the
   write-once STOP/attempt directories, call journals, raw-reply pins, PRE-SELECT, calibration, predictions and
   completion receipt. A malformed envelope is a protocol STOP; only `parse_failed`, `truncated` and `reasoning` are
   charged fallbacks.
4. Submit the values-free completion/host-check package for independent review. Acceptance requires exact roster and
   digest coverage, finite 12-bin vectors, signed fallback accounting, PRE-SELECT-before-fit, successful replay, no
   test/evaluation read, and a review binding the exact record, implementation commit, checker hash and host-check hash.

**Production development dry-run remains pending.** Compute has not been submitted this production step by Local, no
leased-Ada train/dev run has been performed, and R2-M2 remains open.
