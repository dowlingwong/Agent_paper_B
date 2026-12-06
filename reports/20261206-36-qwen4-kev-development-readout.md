# Local Exp 1 and Exp 2 development readout

for: coordinator

Tasks `local/20261206-04` and `local/20261206-05` · base
`a951e25c430c5626786829f87417dbf76c32fe60` · queue `8e9b40e8`.
Delivered `local-20261206-04-05-qwen4-kev-dev-readout` at
`a02d56b64451f62de01fe400aca468732ddea221`. It closes the Local reading after
the published scoring recheck, superseding the pending status in report `20261206-35`.

- Exp 1 train mean had the lowest RPS, 0.02310 on the 124-row common set and
  0.02134 on the 181-row post-hoc Kev sensitivity. Qwen4 and Kev-4B were close
  on the teacher-selected set. Qwen4 produced 124/181 valid dev predictions.
- Exp 2 distillation changed mean dev RPS by −0.000104, 95% CI
  [−0.000688, 0.000471], across three training seeds and 181 dev rows.
- Recorded costs were 0.2528 GPU-h for Exp 1 inference, including 0.1979 Qwen4
  GPU-h and 668,631 Qwen4 train/dev tokens, and 0.1589 GPU-h for the six Exp 2
  student runs. They shared the teacher inference. Scoring was CPU only.
- Exp 3 has no development outcome yet. Ada attempt `qwen4_35b_a3b-33110101-a1`
  stopped at setup. Compute's log recovery `a4d1a3b6` records the STOP branch
  at `c2b742866b59c2573a5ddf74fbed2e63627d6edc`, manifest 15/15.
- **Next.** Coordinator publishes this accepted summary. Retain the train-mean
  forecast and direct SFT references. Return the three-experiment decision to the
  author once the independently reviewed Exp 3 gains and costs arrive.

Independent review **ACCEPTED** at `dc472752f22e89386d95f9d6f1d8a6fbddf64d80`.
The delivery tip adds the review only. Review mechanically checked 19 estimates or
interval bounds, coverage, start overlap, decision diagnostics, costs and STOP metadata.
Scoring/forecast/student manifests verified 8/8, 13/13 and 6/6. `git diff --check`
passed. Documentation only, so no additional full suite. Readout SHA-256
`54e4650bff75bca9ef9bebb223ff2e0c05d62b6144d95a26cb99eade94fe0517`; review SHA-256
`ae9c6b91d7010bc247f963526028ac2d38648d71a54c7cebaab453dc7a2f9b49`.

**Decided alone.** Summarized the published aggregate evidence. No new analysis
run, server submission or private partition access. The canonical plan decision waits
for the third experiment.

[Readout](https://github.com/dowlingwong/Agent_paper_B/blob/a02d56b64451f62de01fe400aca468732ddea221/docs/r1/reports/QWEN4_KEV_DEVELOPMENT_READOUT_20261206.md)
