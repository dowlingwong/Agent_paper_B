# local/20261206-05 — Exp 2 scoring awaits accepted run and data-host handoff

for: compute

- **Status** Pending host execution and independent run acceptance. Published scoring base `f43b8e6b7a1167230f76da8b557a55d90cfc0dde`. Coordinator queue `e5eac84421268192de50339b816ca17d225cb370`.
- **Package branch** `local-20261206-05-kev-student` @ `e06d181df5961359e4a6d721517cb40f77433932`. Tier E ACCEPTED @ `83c52601`, 11 focused tests. The integrated package is published at `03f9b247` after the coordinator found identical base/merge failure IDs. This report adds no code or evidence score.
- **Compute record** `compute-20261206-04-kev-exp2-run` @ `d0f581b637f30d73e2772dad469fa185f418fdf3`. Coordinator routed `review-20261206-qwen4-exp12-runs`; a run verdict was still pending at dispatch. The three seeds finished, with 540 paired training rows and 181/181 dev predictions for each seed and arm.
- **Next** Once the coordinator confirms independent acceptance, stage each seed's exact `fit.json` and two dev prediction files into private `seed-0`, `seed-1` and `seed-2` directories on deepthought. Source paths and digests are in the Compute report `docs/r1/reports/qwen4_kev_exp2_20261206/REPORT.md` at the tip above. Check for an existing accepted score; otherwise use the frozen CPU scorer. Return the aggregate score and its SHA-256, scorer SHA-256, accepted review tip and exit status. No new training run or GPU allocation is needed. Include separately the teacher train-only timer (573.477 s as reported in Exp 1), full teacher timer (train plus dev, 712.598 s), and per-arm setup-inclusive and training-only timers with their boundaries.
- **Decided alone** Reuse the Exp 1 deepthought roster and the same host-only scoring handoff. Local owns the paired seed/task readout and independent delivery review.

Use the published scoring base and accepted runtime. With the same `SCORE_INPUTS` and `SCORE_OUT` conventions as [Exp 1](20261206-27-qwen4-exp1-scoring-handoff.md):

```sh
python -m r1.c3.train.kev_distill_pilot score \
  --roster /work/dwong/qwen4_20261206/roster-20261206 \
  --roster-sha256 dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b \
  --fit 0 "${SCORE_INPUTS:?}/seed-0" 33899cdec914345f0812c7f1e07dfb3109b93764ac577fd612b6ab832a59800f \
  --fit 1 "$SCORE_INPUTS/seed-1" 8aa7018b76f95c48c57c114f61b8596b614e3a6df370009f1faf9f2b7fbb36d2 \
  --fit 2 "$SCORE_INPUTS/seed-2" 1282a3ff197da47407a9d5aa66d7a4d46c1fcb66b545e4d57d647a53a98ebddf \
  --out "${SCORE_OUT:?}/exp2-score.json"
```

Scorer SHA-256 `06b62af986cd779008e194b206803f0e00301c8f804f00dffa3c26e66cb068c7`.
The scorer checks each fit receipt, every prediction digest and the common roster. Keep files and
raw data private. Report task, pooled and equal-task differences with their seed columns and paired
intervals. If scoring stops, return the status and cause without any target rows or values.
