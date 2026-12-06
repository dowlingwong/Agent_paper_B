# Independent review of the Qwen4 and Kev development readout

**ACCEPTED** at `dc472752f22e89386d95f9d6f1d8a6fbddf64d80` for
`local/20261206-04` and `local/20261206-05`, against published base
`a951e25c430c5626786829f87417dbf76c32fe60`. Fresh reviewer `/root/review_readout`.
The sole added document has SHA-256
`54e4650bff75bca9ef9bebb223ff2e0c05d62b6144d95a26cb99eade94fe0517`.

- Checked 19 displayed estimates and 95% interval bounds against the three public aggregate
  JSONs. Also verified the 124/181 coverage, 21 starts, 56 invalid outputs and one truncation,
  all three student seeds at 181 paired rows, the train-mean ranking and the 9/124 and 20/114
  decision disagreements. The 21 starts appear in Kev Phase 1 selection data only, and the
  published score confirms the retained rows contain no exact configuration-pair repeats.
- Checked the inference and training records. The 0.2528 GPU-h inference total includes the
  0.1979 GPU-h teacher cost for the train and dev forecast files. The 668,631 all-row tokens
  exclude the 394 smoke tokens. The 0.1589 GPU-h student total includes all six runs and carries
  no second charge for the shared teacher inference. The −24.81 s comparison is correctly
  treated as confounded by run order and setup.
- Checked the cited STOP at `b2a7c1face4b4ac09da6a11ceb62873b34a26b9d`. The recorded attempt
  ID, four zero counts, server hold and active smoke costs match. The readout leaves the
  proposer decision pending independently reviewed paired outcomes. It scopes the teacher
  and student readings to development and makes no change to the canonical evidence plan.
- All manifest members verified for the published scoring (8/8), forecast (13/13) and student
  (6/6) records. `git diff --check` passed. No code changed and no test suite applies. The
  review used aggregate and operational records only.
