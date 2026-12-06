# local/20261206-08 — T1 train/dev rerun under neg_inf: exact production package (Paper B; short desk unit, run alongside the Qwen4 cards)

C15 neg_inf coverage accepted and merged on `main` `37240d26` (record `docs/r1/reports/g5_p11_c15_neg_inf_20261206/`, candidate-code manifest file
sha256 `9566935e…bd5a34`; review `G5_P11_C15_NEG_INF_COVERAGE_REVIEW_20261206.md` ACCEPTED WITH MINORS @ 91523c94). Authority: the 4 Dec signed T1
cells + R1-G5-S8-READINGS-AMENDMENT + R1-G5-P11-C15-NEG-INF (FIX_BASE 7adb9b4b).

Per `docs/r1/proposals/g5_p11_c15_neg_inf_20261206/RELEASE_DELTA.md` ("Before dispatch, the coordinator and reviewer check the exact production
package with the accepted coverage pins filled"): render the exact TASL-2 driver for a fresh attempt — the 4 Dec package's sequence with the delta's
substitutions filled (executable-diff base 7adb9b4b; the accepted coverage record's candidate-code manifest copy and digest; `authority.py` call;
amendment checks; node-spec preflight; the corrected 5 Dec driver fixes incl. the `T1_RELEASE_WORK` export), fresh private output paths, the
reader-log before/after capture, and every ignored capture force-added. Inert dry-run of every preflight step that can run off-host. Independent tier-E
review of the exact driver; then the coordinator cards Compute for the rerun. Keep the signed package byte-identical.
