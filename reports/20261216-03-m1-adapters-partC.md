# local/20261216-03 part C — P0 · shared M1 adapter contract (tier 2) — PARTIAL DELIVERY, C SHIPPED

for: coordinator / compute

## Stated before the work

- **Task ID.** `local/20261216-03` part C (first of the two parts; A/B remain open and are queued after
  `local/20261216-02` per `origin/coord/coordinator:STATE.md` at
  `b37143cdcfe3ea6586c6f908e11cf02cec3d74d5`, which adds `-04` and `-05`).
- **Pause and holder.** Owner restart active in the fetched `STATE.md`; holder `COORDINATOR` names
  session `76a2b79d-65d0-4c04-a0d3-d6927049c233`. No pause block found.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`;
  `origin/coord/coordinator` `b37143cdcfe3ea6586c6f908e11cf02cec3d74d5`;
  `origin/coord/local` `8744e103926a4c71690ec722716f668a7a23159a`.
- **Next action stated before the work.** Ship part C first: the M1 adapter contract for
  `compute/20261216-02` with 12 categories by ID, inert bin preserved, strict JSON/normalisation fixtures,
  option-order stability, truncated-edit/invalid-JSON failures, Lightning single-token readout binding and
  the with/without-edit prompt pair. No model run, scoring, release or formal read.

## Result (five lines)

- **Part C delivered on its own remote task branch**, based on `origin/main` `bb4ab18d3`:
  `local-20261216-03-m1-adapters` @ `c46f957a8bd0b320352f1f625e08c9f76d9c2b11` (tree
  `b8e6841da699e9212ea3693f97c22700a7daca50`). Two files added:
  `r1/c3/m1_adapters.py` sha256 `96f071f4257995b8ab3d103c81fc79456bda22214d14a59c3ca2046fed967d50`
  and `r1/tests/test_m1_adapters.py` sha256
  `3fc76ad34c0f0b0a05bb3e76b9f07a7d0187c1aee80484cd4fc7f504223cfc31`. Advertised SHA verified with
  `git ls-remote --refs`; no existing file, PIN, PLAN row or branch changed; no local branch created.
- **Contract shipped (12 categories by ID, inert preserved).** Canonical IDs `0..11` (`0` = inert,
  `1..11` = the standardised-gain intervals) match `labels.BIN_NAMES`/`train.types.BIN_OPTIONS` exactly.
  Structured responses use `{"distribution": {...}}` or `{"distribution": [{"category_id": id,
  "probability": p}, ...]}` and are mapped by category ID, never by list position; all 12 IDs are required,
  duplicates/missing/extra IDs are refused, probabilities must be finite in `[0,1]` and sum to 1 within
  `1e-3`, and the inert bin is retained. Strict JSON rejects invalid text, duplicate object keys, `NaN`/
  `Infinity` and extra top-level/object keys. Logit responses use `{"logits": ...}` with the same
  ID-complete contract and stable softmax.
- **Lightning readout binding.** `verify_single_token_identifiers(tokenize, prefix, identifiers,
  reasoning_mode=...)` requires one fixed non-empty common prefix, exactly 12 category identifiers, each
  extending the prefix by exactly one token, and 12 distinct token IDs; it records the reasoning mode and
  refuses multi-token/duplicate/missing/empty-prefix cases. `readout_distribution`/`parse_lightning_readout`
  then return the normalised softmax over category IDs, preserving bin 0. An incompatible interface is a
  coverage result; it is never silently re-bound.
- **Prompt pair / truncation.** `prompt_pair(prompt)` returns `(with_edit, without_edit)` for
  `DecisionPrompt`s: the without version keeps the same state, question, options, group and option order,
  replaces the whole proposal with `NO_EDIT_PROPOSAL` and drops edit-derived meta (only
  `proposal_id`/`split`/`option_perm` plus `without_edit=True` survive). `prompt_pair_text` gives the
  neutral renderings. Truncated edits fail with `M1TruncatedEdit` (metadata flags, diff `lines_kept <
  lines_total` or `chars_kept < chars_total`, or `[cut]`/`[truncated]`/`<truncated>` proposal markers);
  empty proposals fail. No edit clue from the current proposal appears in the without text.
- **Tests / review.** Focused synthetic lane in the Python 3.14.5 / NumPy 2.5.5 / SciPy 1.18.1 /
  threadpoolctl 3.8.0 / pytest 9.2.0 venv:
  `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_m1_adapters.py` → **9 passed, 0 failed**
  (0.52 s). Covered: category IDs/inert/bin labels, normalization and boundary probabilities, missing/
  extra/duplicate IDs, invalid JSON/duplicate keys/NaN, logits/softmax stability, single-token binding and
  order invariance, with/without-edit clue absence, option permutation, truncated edits and invalid options.
  Tier 2: no Science review/signature required; Coordinator technical acceptance owns the verdict. No full
  suite run (new module, targeted tests only).

## Compute handoff (for: compute) — ready now

- Use `r1/c3/m1_adapters.py` at task branch tip `c46f957a8bd0b320352f1f625e08c9f76d9c2b11` (or the accepted
  branch tip named by the Coordinator). Public API: `CATEGORY_IDS`, `CATEGORY_OPTIONS`, `CATEGORY_NAMES`,
  `option_labels(order)`, `parse_structured_distribution(text)`, `parse_structured_logits(text)`,
  `verify_single_token_identifiers(tokenize, prefix, identifiers, reasoning_mode=...)`,
  `readout_distribution(logits_by_category_id, binding)`, `parse_lightning_readout(text, binding)`,
  `prompt_pair(prompt)`, `prompt_pair_text(prompt)`, `check_edit_not_truncated(prompt)`.
- Adapters should render option text from `option_labels(order)` (or the existing prompt), map structured
  outputs by category ID into the contract shape, and call the parser; never pad a missing bin, coerce
  invalid JSON or score a truncated edit. For Lightning, fix one common prefix and verify the 12
  single-token identifiers per model revision with its tokenizer, recording the reasoning mode in the
  binding. Any refusal is reported as a coverage result for that model/row, not silently repaired.
- Part A/B of this card (selectors module/tests and candidate inventory) remain; they need the actual
  grouped folds/counts from `local/20261216-01`'s Compute run and follow `local/20261216-02` in Local's queue.

## What happens next / state

- **Coordinator:** accept part C technically; carry the task branch and the pending A/B part of
  `local/20261216-03`; no main publication requested by Local.
- **Local next:** `local/20261216-02` (LeadingOnes CPU technical acceptance) in the same round, then
  `local/20261216-04`, then `local/20261216-03` A/B, then `local/20261216-05` (P1). D.3c stays P2.
- **Active jobs:** none started; no remote job/submission/billing ID created or changed. All existing
  Compute/remote jobs untouched.
- **Slot state on release:** task slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213`
  is clean and detached at `c46f957a8bd0b320352f1f625e08c9f76d9c2b11` with no dependency on the remote
  data; it will be released to the next Local card in this round. Report slot is clean at the previous
  `coord/local` tip and now carries this report. No inherited temporary local name; no new local branch
  (20/20 maintained).
