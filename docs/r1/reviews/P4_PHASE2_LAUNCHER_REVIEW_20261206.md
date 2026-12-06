# Independent Tier-E review of the P.4 phase 2 launcher

Task `local/20261206-13`. Review candidate
`7938284315f9275c699777e85d7674ef481b1511`, launcher parent
`2b2b750b488c021382c9066ce8c135b154c68f62`, base
`30980ab3efd2363bded6abb255831509c4d38c98`. I reviewed a detached copy
of the candidate and the production primitives at the separately bound
data caller. I used synthetic rows and the test's disposable signing key.
No host workload, project signature, protected-data read or publication
was performed for this review.

## Findings on the initial candidate

- **B1. Every real checkpoint is refused after training.** The launcher's
  `checkpoint_digest` reads `stage_s/best/record.json`. Both Kev wrappers
  and both Qwen controls save `stage_s/best/manifest.json` through
  `r1/c3/train/model.py` at `a951e25c`. `record.json` is the HashBag
  fixture filename, as the phase-1 arm pin helper also documents. A
  successful model fit therefore reaches neither its suite report nor
  its completion receipt, even though the fixture passes.
- **B2. The Qwen control uses the secondary readout.** The candidate
  uses `softmax12` for all four arms. The pinned `R1-CONTROL-READOUT`
  and `R1-C3-POOL` decisions require the fresh LayerNorm/linear head
  for the primary Qwen controls. The model implements this as
  `linear12`. `softmax12` gives the native bin-token readout on the
  Qwen control and is the appropriate native readout on Kev.
- **B3. A valid PRE-SELECT primary can miss calibration.** The launcher
  independently picks the primary Kev across both bases and variants,
  then selects an arm's calibrand within that arm only. The 1e-9 tie
  window makes the two choices non-transitive. For example, with Kev-4B
  pooled at 1.0, Kev-0.8B pooled at 1−0.6e−9, Kev-0.8B sweep2_only at
  1−1.1e−9 and Kev-4B sweep2_only at 0.9, the primary is Kev-0.8B pooled,
  but calibration of Kev-0.8B takes sweep2_only. I reproduced this with
  the unchanged `arms_freeze.choose`.
- **M1. The freeze adapter is still needed.** The existing
  `arms_freeze.a5_pin_binding` expects a `trackp_p4_arm_pin/…` grid row
  containing `best_tree_sha256` and `temperature_sha256`. Launch receipts
  carry the best manifest's digest and calibrated files. The handoff
  should identify the conversion and artifact check as a prerequisite
  to arms freeze or produce compatible pins directly.
- **M2. Complete resource accounting on the operational handoff.** The
  initial fit receipt lacked an explicit host. The GPU lease ends while
  the forecaster remains live and the CPU suite report is assembled.
  Keep the GPU lifetime within the counted lease and say how the
  operator records stopped attempts, start/end occupancy and the first
  cumulative crossing of the proposed 255 held device-hours. The
  handoff should preserve the Paper A priority check on Ada and make
  the proposed empty-card admission explicit.
- **m1. Refusals from the existing runtime helpers escape the clean
  STOP interface.** `p4_lib.Stop` and `p4_phase1.P4Stop` are subclasses
  of `Exception` outside the launcher's catch tuple. The runtime
  mismatch or tokenizer validation failure refuses to continue, but
  prints a traceback and exits one. Wrap those calls narrowly so
  expected production refusals have the documented STOP form.

## Checks on the initial candidate

- The launcher keeps the preflighted data caller byte-identical.
  It imports the weighted loader, shared Stage S loss and suite reporter
  from that caller. Data build delegates to the original authority and
  train/dev guards. Every non-roster operation checks the published
  authorization and the exact signed single-file commit.
- The roster enumerates 72 full grid cells and 324 fold grid cells,
  restricts the fold fits to Kev, and prices 72 conditional learning
  cells below the actual train-set counts. Empty autoresearch
  leave-one-suite-out is explicit.
- The unsigned draft parses with 17 distinct keys and has the reserved
  run ID, the proposed 255 held-device-hour threshold, no 896-token
  measurement claim, the textual readings bind and the exact PLAN-row
  format. The final preflight SHA is
  `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df`.
  The data spec SHA is
  `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb`.
  The initial launch-spec SHA was
  `da3280b934d832cbffa67de493de405a36c98c1f5779ee2c79bd7e0a8b9361dc`.
- The two focused phase-2 test files passed **13/13** on the initial
  committed candidate. The signed-fixture unit verifies acceptance and
  refusal for one-file commits. It does not substitute for the
  coordinator's end-to-end published-fixture authorization simulation.
  The candidate's stand-in checkpoint test did not cover B1.

**Initial verdict: CHANGES REQUIRED.** Recheck the corrected launcher,
its regenerated signing bytes and the revised unsigned note before
production signing.
