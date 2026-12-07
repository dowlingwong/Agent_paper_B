# Independent tier-E review of the P.4 A5 predict-only package

Task `local/20261208-01`. Published base `5766d5a092d496942997fb497d95d43d95ac63ba`.
Initial candidate `8d95e1af4a2a41b77b1cf59f3d9efee3bb94f2fb`.
Accepted executable commit `ee414a9bcfd1431c791097eae8dfd5ae2e51300e`.

## Finding and recheck

The initial candidate bound the Sweep 2 index and feature table, then hashed the campaign
ledgers and root records after accepting them. A feature vector is an incomplete binding
for the rendered prompt. I reproduced this on a synthetic two-trial ledger by changing
the first trial's recorded gain. The second trial kept the same feature hash and its
history text changed. I withheld acceptance pending a check against the original extract.

The recheck passed. The staged index binds the published `EXTRACT.json` at
`82c7605291cc07d5d06dc610c6f9a34e6e8d417e62cadb7de7ca59d7b103a4da`.
The extract contains 594 entries, including 288 ledgers and 288 start records.
The runner checks the mode manifests before handing them to the replay resolver. It
checks each used ledger and start record against the extract before parsing those
exact bytes. It refuses aliased and nonregular paths, known label and evaluation fields,
and EXAM records. Its regression test changes a synthetic history value and sees refusal.

## Checks at the accepted commit

- The signed-plan gate uses the published main commit, a unique author row and the exact
  note digest. It requires the reviewed executable commit to be on main and the tracked
  checkout to be clean. The unsigned note, a changed executable checkout and a later
  test release decision refuse in the synthetic tests. The draft stays unsigned.
- The table and index hashes match the published P.4 data spec. The split binding matches
  P3 v2. The roster matches the four full arms, seven T0 node folds and two T1 suite folds.
  The full arms include the WDBC sensitivity row. Fold arms predict their held-out
  population, and the empty autoresearch suite remains a STOP. Synthetic roster checks
  exercise test proposal IDs without consulting test labels.
- I independently reproduced 13 PRE-SELECT choices and dev-value maps from the committed
  selection metadata, using the score, tie margin, pool and base-size order. All 13
  checkpoint-tree and checkpoint-manifest digests match those choices. The renamed
  calibration publication field describes its source. The frozen secondary Qwen definition
  binds the linear-head checkpoints and the existing native bin-token projection code.
- The production path checks the selected tree, checkpoint manifest, calibration digest and
  provenance, registry and staged weights before loading the model. Independent synthetic
  mutations of the tree, manifest, calibration file, registry and staged-weight map all
  refused. The model path is inference only and conditions the saved temperature on
  non-inert bins as phase 2 did. It assigns a deterministic inert vector to a no-op and
  validates the complete set of finite 12-bin outputs. Each completion receipt binds the
  inputs, model artifacts, actual prompt digest and predictions digest.
- The reviewed handoff takes an Ada lease with the memory floor and records start and end
  occupancy. It retains failed directories and keeps proposal-level outputs private. The
  12 held device-hour threshold has a transparent planning calculation. Compute still needs
  the eligible-host synthetic timing and the published authorization before evidence work.
  Verify that the standard Ada launch environment puts `uv` on PATH before the host check.
  This was a phase-2 setup dependency.
- Focused tests passed 8/8. The package and arm-pin manifests verified 15/15 and 23/23.
  The base-to-tip diff passed `git diff --check`. The Local worker owns the separate
  full-suite comparison. This review used committed metadata and synthetic inputs only.
  It did not open a sealed payload, read real test proposals or labels, or start a host job.

The accepted input manifest has SHA-256
`cad7975049251994ff1d38139946231d139e515dd553134cb514dc2f2ca1778a`.
The accepted runner has SHA-256
`6437f0218daaf863885be2b5011b2ce574fd6f508750cbf86bc4444c1498ed26`.
The coordinator can present the exact note for signature once the suite comparison passes.
Seal and bind the resulting forecasts into the arms-frozen record before a separate test-label
or evaluation release.

FINAL VERDICT: ACCEPTED @ ee414a9bcfd1431c791097eae8dfd5ae2e51300e
