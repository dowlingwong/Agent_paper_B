# Independent review of the E-INT next-step decision sheet

Task `local/20261129-18`. Independent Codex reviewer `eint_review`.
Base `0ae64901a1f9e7858e71d80f7b765eb2ebc29a34`.

## Round 1

**NOT ACCEPTED** at `ec5f2d7982d1acf7bdc0ce0d270d1016e9f78463`.
The PLAN authority link omits the `-author` suffix from the section fragment. Four
linked files resolve, and the authority link should navigate directly to its governing row's section.

- Recomputed all 20 raw result hashes and matched them to the published confirmation summary.
  All attempts completed. At context 1536 the capped B and A+B peaks were 2210 and
  2156 MiB, giving 30 and 84 MiB headroom at the common 2240 MiB cap. The two
  high-cap B repeats both reserved 2354 MiB and allocated exactly the same peak
  bytes as capped B. At context 2048 both layouts reserved 3144 MiB. The loader
  constructs dense attention by padded context, consistent with the measured four-row batches.
- The proposed 2176 and 2208 MiB caps lie strictly between the capped peaks.
  Those peaks motivate a short empirical check under the allocator without predicting which
  results will OOM. Two fresh processes per layout and cap give eight attempts. Four cells on
  each of two further seeds add at most eight confirmations. Extrapolating the 144-second
  lease gives 0.016–0.032 GPU-h before allowance for overhead. The 0.02–0.04 GPU-h estimate
  is reasonable. Read the sole qualifying cap as the confirmation choice if exactly one qualifies.
- The census option correctly restricts the negative-cross-entropy interaction to complete
  matched seeds and has no established feasibility contrast at the selected point. The earlier
  successful lease was 559 seconds (0.155 GPU-h), so about 0.2 GPU-h is a reasonable planning
  estimate. Stopping preserves the current limitation and costs zero additional GPU time.
- The decision sheet covers all three options and asks for author approval before the added
  measurements. A later census requires a separate stage decision and reviewed binding.
  `git diff --check` passed. The candidate consists of one Markdown file. No code suite,
  GPU job, or sealed partition was needed.

## Round 2

**ACCEPTED** at `4a8a148b68d5b09fd15a6fa72fd31e1b6cbf31dc`. Rechecked all four
links against the committed files and the corrected PLAN heading fragment. The
confirmation rule now selects the highest qualifying cap when at least one qualifies.
Those two edits are the entire revision. `git diff --check` passed against the
published base. The reviewed sheet has SHA-256
`f4056d340c6f656a129c07846ee1d92389ecc90b819debc5364d14c19527507a`.
