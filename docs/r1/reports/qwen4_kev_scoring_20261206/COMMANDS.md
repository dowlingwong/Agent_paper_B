# Exact commands — Qwen4 / Kev Exp 1 and Exp 2 frozen scoring

Host `deepthought`, user `dwong`, CPU only. Checkout
`/ceph/dwong/qwen4_20261206/repo-score` at
`f43b8e6b7a1167230f76da8b557a55d90cfc0dde`. Python
`/home/dwong/anaconda3/bin/python3` (3.12.2, NumPy 1.26.4). Private attempt directory
`/ceph/dwong/qwen4_20261206/scoring-out/attempt-20261206-a`; private inputs
`/ceph/dwong/qwen4_20261206/scoring-inputs`.

## Exp 1 primary

```sh
cd /ceph/dwong/qwen4_20261206/repo-score
python -m r1.c3.train.qwen4_pilot score \
  --roster /work/dwong/qwen4_20261206/roster-20261206 \
  --roster-sha256 dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b \
  --qwen4 /ceph/dwong/qwen4_20261206/preds/pred-qwen4-dev.jsonl \
  --qwen4-sha256 a6b40e7f647805b74d8384cf3b6a98d7de066584b557cc75edfd5152919a7e71 \
  --kev-08b /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-0.8b-dev.jsonl \
  --kev-08b-sha256 74e7be62098f6a16935dece5dc7f437a8d378a914f2efeace653808d750dd5f8 \
  --kev-4b /ceph/dwong/qwen4_20261206/scoring-inputs/pred-kev-4b-dev.jsonl \
  --kev-4b-sha256 429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded \
  --out /ceph/dwong/qwen4_20261206/scoring-out/attempt-20261206-a/exp1-score.private.json
```

## Exp 2 paired distillation

```sh
cd /ceph/dwong/qwen4_20261206/repo-score
python -m r1.c3.train.kev_distill_pilot score \
  --roster /work/dwong/qwen4_20261206/roster-20261206 \
  --roster-sha256 dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b \
  --fit 0 /ceph/dwong/qwen4_20261206/scoring-inputs/seed-0 33899cdec914345f0812c7f1e07dfb3109b93764ac577fd612b6ab832a59800f \
  --fit 1 /ceph/dwong/qwen4_20261206/scoring-inputs/seed-1 8aa7018b76f95c48c57c114f61b8596b614e3a6df370009f1faf9f2b7fbb36d2 \
  --fit 2 /ceph/dwong/qwen4_20261206/scoring-inputs/seed-2 1282a3ff197da47407a9d5aa66d7a4d46c1fcb66b545e4d57d647a53a98ebddf \
  --out /ceph/dwong/qwen4_20261206/scoring-out/attempt-20261206-a/exp2-score.private.json
```

## Exp 1 full-roster Kev / train-mean sensitivity

```sh
cd /ceph/dwong/qwen4_20261206/repo-score
python /ceph/dwong/qwen4_20261206/scoring-out/attempt-20261206-a/full_roster.py \
  /ceph/dwong/qwen4_20261206/scoring-inputs \
  /ceph/dwong/qwen4_20261206/scoring-out/attempt-20261206-a
```

The helper is committed here as `score_full_roster.py`. It calls the frozen `qwen4_pilot.score`
with the two Kev dev forecasts only, checks `common_rows == 181` and `roster_search_starts == 21`,
removes `decision_disagreements`, and writes `exp1-kev-full-roster.json` with `xb`.

## Sanitization

```sh
python /ceph/dwong/qwen4_20261206/scoring-out/attempt-20261206-a/sanitize.py \
  /ceph/dwong/qwen4_20261206/scoring-out/attempt-20261206-a
```

It removes `decision_disagreements`, replaces
`dev_starts_also_present_in_kev_phase1` with its count, and writes the three committed public
JSONs under `public/` with `_meta` binding each to its private source digest.

## Private-input digests

```
dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b  roster-20261206/manifest.json
a6b40e7f647805b74d8384cf3b6a98d7de066584b557cc75edfd5152919a7e71  pred-qwen4-dev.jsonl
74e7be62098f6a16935dece5dc7f437a8d378a914f2efeace653808d750dd5f8  pred-kev-0.8b-dev.jsonl
429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded  pred-kev-4b-dev.jsonl
33899cdec914345f0812c7f1e07dfb3109b93764ac577fd612b6ab832a59800f  seed-0/fit.json
8aa7018b76f95c48c57c114f61b8596b614e3a6df370009f1faf9f2b7fbb36d2  seed-1/fit.json
1282a3ff197da47407a9d5aa66d7a4d46c1fcb66b545e4d57d647a53a98ebddf  seed-2/fit.json
```
