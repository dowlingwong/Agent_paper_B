# local/20261213-08 — D.3c S2 driver: fix X1 so the signed note can be consumed (blocking the smoke signature)

Combined coordinator tier-E review: branch `review-20261213-d3c-combined-claude` @ 90b3197ee5ab9eef916e6974d17680e4edc0c978,
docs/r1/reviews/D3C_COMBINED_TIER_E_REVIEW_20261213.md — read it in full. Base: `local-20261212-d3c-s2-smoke-driver` 9fa56be7d.
X1: `d3c_smoke.py` refuses `<pin>` in launch_spec_sha256 / independent_review_commit / launch_id_and_fresh_attempt_root (:357) and
requires them to match the addendum (:868), while the proposer attestation must postdate signed_utc (:876). The draft has the author change
only approved/signed_by/signed_utc and the coordinator fill those three in the addendum. Fix: read the three values only from the addendum
(which binds the note hash); add a regression test that loads the real draft d9adc780 with only the three signature fields changed.
Also take M1 (baseline success required per campaign; ok/divergent counts and shortest run time recorded), M2 (stub fault check uses the
pinned A1 prior), M3 (classification/evidence_authority in the summary; refuse an output root inside the repo) if each is small.
Report the new d3c_smoke.py sha256 for the draft. **Scope: only these items. One worker review; no recheck loop — the coordinator does the
final diff check.** Run after local/20261213-01 (P0) unless that is waiting on a test run.
