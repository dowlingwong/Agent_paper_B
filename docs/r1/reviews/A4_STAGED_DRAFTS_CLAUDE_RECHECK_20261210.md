# Recheck: A4 staged drafts after the text fixes (tier E, independent)

## Scope and method

**Target.** Branch `writer-20261210-04-a4-draft-text-fixes` @ `681783256083360f1bc29710bbb4affb41becd9a`, one commit
on `3d5822c6`. It makes three changes:

- the amendment is renamed `…_20261210.md` (57 % similarity);
- the authorization is re-created as `…_20261210.md`, replacing the `…_20261208.md` file;
- a new `docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md`.

**Prior review.** `A4_STAGED_DRAFTS_CLAUDE_REVIEW_20261210.md` on this branch (NOT ACCEPTED @ `3d5822c6`, commit
`883aebbd`).

**Also read.**

- The Local card `tasks/local/20261210-01-a4-gate-release-path.md` on `origin/coord/coordinator`.
- On main @ `346562a0`: `r1/c3/release.py`, `C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md` (`edcd696a…`, verified) and
  the confirmed record (`4818c70b…`).

I used committed bytes only and read no test or evaluation value.

## (1) T1–T8 applied, with no other substantive change: pass

| Fix | Where | Result |
|---|---|---|
| T1 | Authorization header ("D.3b is complete … 10 December work order"), Runtime ("Admission follows the live queue under R1-STEP-ORDER"), amendment §1.1 ("D.3b used that record … and is complete") | Applied |
| T2 | Authorization item 2: `finish_reason`, cap from the preflight with ≥2× headroom (proposed 256), `truncated`/`reasoning` fallbacks counted; fallback, retry and threshold as decision slots | Applied |
| T3 | Authorization: a table of the record's `feature_tables`/`label_tables` digests, plus the 6,658-ID roster digest to be derived and bound in the manifest | Applied. All six digests equal the confirmed record (sweep2 `379b17ca…`, `de95b218…`, `7487b627…`; g5 `e00dcaaa…`, `aa65bceb…`, `08db6e05…`) |
| T4 | Item 3: "(`typed_to_bins` on raw answers, identity `IsotonicMap`)" | Applied |
| T5 | Item 1: `CUDA_VISIBLE_DEVICES=<leased UUID>` and the all-card check after load and before sealing, **plus** the same check for the replay process. Runtime: fresh-process dev replay, identical raw replies, 0.0001, same build and class, replay calls accounted | Applied. The additions are improvements |
| T6 | Amendment §2: `calibration_mode: "isotonic"`, the `--artefact-root` convention, `preselect` as a committed `{path, sha256}` file | Applied |
| T7 | Release definition as a decision slot; the §6 STOP extended to the supplementary record; the explicit G.5 code-pin supersession plus a new checker module with `arms_freeze.py` unchanged | Applied |
| T8 | Authorization access paragraph and amendment §1.2 | Applied. "Baseline server settings / calibration approach / including the pending calibration target and the preflight-derived cap" are faithful refinements |
| B1 | Item 4 decision slot with the recommended formula and the zero-weight rule | Applied |

The rest of both drafts is unchanged in substance. The only other edit is the companion links updated to the
`_20261210` paths.

## (2) The decision slots, and the exact signable text after filling

Each slot below is shown as it should read after the author's decision. These are the recommended values. Two
slots need a small wording change before they are unambiguous.

**D1. Release definition (amendment §1.3).** This slot is unambiguous. Filled:

> **Release definition.** “Test or evaluation release” means the first published R1-S2-LABELS-TEST-RELEASE or
> R1-T1-LABELS-TEST-RELEASE row (`release.ROWS`). D.3a/D.3b closed-loop releases fall outside this definition.

**D2. Calibration target (authorization item 4).** Replace "The review recommends …" with an imperative and name the
label source. Filled:

> **Calibration target.** For each fitting row, `soft` is that row's 12-bin soft label from the receipted train/dev
> label block. Fit `p_no_effect` to `soft[0]` with unit weight. Fit `p_positive` to
> `(soft[7:12].sum() + 0.5 * soft[6]) / (1 - soft[0])` with weight `1 - soft[0]`. Rows with `1 - soft[0] < 1e-12`
> skip the division and take zero weight in the `p_positive` fit. This target conditions on some effect, as the
> question and `typed_to_bins` require, and keeps the half-central-bin convention.

**D3. Fallback and retry (authorization item 2).** Name the denominator: the replay must not dilute it. Filled:

> **Fallback and retry.** If fallbacks of any reason exceed **1%** of the prediction pass's model calls (replay calls
> excluded), the attempt is a protocol STOP. Attempt 2 is allowed only after a recorded infrastructure STOP of
> attempt 1 with the scene preserved. There is no third attempt.

**D4. Reporting threshold (authorization Runtime and note block).** Filled:

> **Reporting threshold.** 8 held device-hours.

and in the note block, `reporting_threshold_held_device_hours: 8`.

**D5. Card policy (authorization Runtime).** As drafted, "the reviewed margin" is not a number, so the slot is
**ambiguous**. Filled:

> **Card policy.** Prefer an empty RTX 6000 Ada. A shared RTX 6000 Ada is eligible under R1-CARD-SHARE and
> R1-D3B-SHARED-ADMISSION if, at admission, it has free memory of at least the larger of 34 GiB (the D.3b shared
> admission floor for the same model, server and flags) and the preflight-measured peak plus 4 GiB. Bind that floor
> in the signed note. Never touch another user's process. The replay runs on the same build and GPU class.

## (3) The G.5 code-pin supersession draft: correct in substance, three fixes needed

**What is correct.**

- The draft identifies the original amendment's digest `edcd696a…` and implementation commit `8af98215…`. Both
  match PLAN §10 R1-G5-TAILS-PREREG-AMEND.
- All seven unchanged candidate pins equal the original amendment's signed values and the current main files:

  | File | Pin |
  |---|---|
  | `gate.py` | `a3f7d002…` |
  | `gate_input_builder.py` | `0feed789…` |
  | `labels.py` | `8f2d5569…` |
  | `arms_freeze.py` | `2676cff8…` |
  | `arms_constants.py` | `ec0c8aa5…` |
  | `sft_data.py` | `148d4ab3…` |
  | `fold_analysis.py` | `95479910…` |

- The superseded `release_sha256` `5b5f6d4f…` equals the original pin and the current `release.py`.
- `arms_freeze.py` is re-pinned at its unchanged value, which is consistent with "leaves `arms_freeze.py`
  unchanged".
- Scientific bindings and historical receipts stay on the original amendment. `g5_tail_amendment_sha256` is
  preserved, the supersession is bound separately in new test-release rows and receipts, and synthetic tests
  cover both routes and a late attachment.

**S1. The signed block is not self-sufficient.** `_g5_tails_prereg` takes its pins from the signed amendment's final
fenced block, with an exact key set. The supersession's block carries only `release_sha256`. The resolver can verify
"the complete effective code-pin set" from signed bytes only if every key is in that block. Replace the block with:

```text
frozen: true
base_preregistration_sha256: aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5
original_amendment_sha256: edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d
implementation_commit: <reviewed published implementation commit>
code_review_commit: <independently accepted review commit>
gate_sha256: a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23
gate_input_builder_sha256: 0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e
labels_sha256: 8f2d55696a92e3c0c0df3f192e134530bf48ee07b3f7c23dd8c5fa86d1398792
arms_freeze_sha256: 2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd
arms_constants_sha256: ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef
sft_data_sha256: 148d4ab37f8d8c6aa688a59a4c02cce6f1ce37c1c7b4767a008f44965ff1816f
fold_analysis_sha256: 954799103727bfcf384ac7896f59808dbbf1a80d9a2875a8327c7eb124d0b995
release_sha256: <reviewed replacement release.py digest>
a4_supplementary_sha256: <reviewed new A4 checker module digest>
release_prerequisites_sha256: <reviewed release prerequisite checker digest, if a separate module>
signed_by: <author signature>
frozen_utc: <YYYY-MM-DDTHH:MMZ>
```

State that the resolver requires exactly this key set, that each pin equals both the committed file and the file at
`implementation_commit`, and that `original_amendment_sha256` equals the digest in the R1-G5-TAILS-PREREG-AMEND row.

**S2. The new checker module has no pin.** The draft binds it only through the implementation commit. `release.py`
will call it on both routes, so it belongs in the effective set, as above (`a4_supplementary_sha256`, and the
prerequisite checker if separate). Add the row or rows to the effective-pin table.

**S3. The scope must include train/dev reads, and the sequencing must say so.** Every partition read goes through the
same resolver: `open_partition` → `release_row` → `prereg_frozen`, and `prereg_frozen` calls `_g5_tails_prereg`
whenever the tail-law amendment is published (`release.py:411–412`). That resolver checks `release_sha256` against
the committed file.

So once a modified `release.py` is on an execution checkout, **every train/dev label-block read STOPs** until the
supersession is signed and the revised resolver accepts it. That covers A4's PRE-SELECT and calibration, and C1. Add
to "Resolver and publication conditions":

> "The revised resolver governs every partition read, train/dev included. The `release.py` change is merged to main
> only together with, or after, the published signed supersession. Until then, any execution that reads a train/dev
> partition, including the A4 run, uses a commit whose `release.py` is byte-identical to `5b5f6d4f…`."

Also replace "for prospective release execution" in the Scope section with "for all prospective partition access
and release execution".

## (4) What remains, split by signature

**Amendment** (`C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261210.md`). It is signable once three things are done:

- **(a)** The author fills D1 with the recommended text, or an alternative.
- **(b)** Two wording edits that keep signed text from going stale:
  - §1.2: "including the pending calibration target" → "including the calibration target";
  - §2: change the link text "a [signed amendment](…_DRAFT_20261210.md)" to "a separately signed code-pin
    supersession amendment (draft: `docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md`)",
    so the signed amendment does not present a draft as signed.
- **(c)** The coordinator publishes it with its PLAN row.

The amendment does not depend on D2–D5. Those live in the authorization.

**Authorization.** Still open:

- D2–D5 filled (D5 with a number);
- the 6,658-ID roster digest value;
- the preflight-derived cap;
- items 3–11 of the prior review, unchanged:
  - Local code: runner, dev scorer and calibration, replay, record assembler and checker in a new module,
    `release.py` routes;
  - the supersession with S1–S3 fixed, signed alongside;
  - independent review and the full-suite comparison;
  - Compute: Ada preflight and host pin verification;
  - author signatures.

  The note's `code_commit`, `code_review_commit` and `inputs_manifest_sha256` depend on those items.
- **Sequencing per S3.** The A4 production run either uses a commit with the original `release.py` or waits for the
  signed supersession.

**Supersession.** Not signable until the implementation exists. It needs S1–S3 and its own tier-E review at the
implementation tip.

## Verdict

- T1–T8 and B1 are applied faithfully.
- D1, D2 (after the label-source wording), D3 (after the denominator wording) and D4 give signable text. D5 needs a
  numeric floor.
- The supersession draft is correct in its pins and scope but needs S1–S3.
- The amendment is **signable once D1 is filled and the two wording edits in (4)(b) are made**.

FINAL VERDICT: ACCEPTED WITH MINORS @ 681783256083360f1bc29710bbb4affb41becd9a

---

# Addendum: author decisions filled in, @ `28adcf515eabb74ede48a872953d5f507d19d746`

**Target.** Branch `writer-20261210-04-a4-author-decisions` @ `28adcf51`, which adds `d75b69fb` and `28adcf51` on top
of `68178325`.

**Authority.** The author decisions are PLAN §10 "10 December 2026 (a)", R1-A4-DECISIONS, on main @ `f09d73f1`. I
read the quoted text in full.

## 1. Amendment: pass

The diff from `68178325` to `28adcf51` changes three lines of the amendment, and nothing else:

- **§1.2.** "including the pending calibration target" now reads "including the calibration target".
- **§1.3, D1.** It reads: "**Release definition.** “Test or evaluation release” means the first published
  R1-S2-LABELS-TEST-RELEASE or R1-T1-LABELS-TEST-RELEASE row (`release.ROWS`). D.3a/D.3b closed-loop releases fall
  outside this definition." It cites R1-A4-DECISIONS at `f09d73f1`. This is exactly R1-A4-DECISIONS (5).
- **§2.** "a [signed amendment](…)" now reads "a separately signed code-pin supersession amendment (draft:
  `docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md`)".

No `<author decision>`, pending or recommended slot remains. The only placeholders left are `<path>` and `<hash>` in
the proposed PLAN row, which are filled at publication, and `<finite … score>` in the §2 field schema, which is
schema notation.

## 2. Authorization: pass

Each decision slot matches R1-A4-DECISIONS:

| Slot | Authorization text | R1-A4-DECISIONS |
|---|---|---|
| D2 | `p_no_effect` → `soft[0]`, unit weight; `p_positive` → `(soft[7:12].sum() + 0.5·soft[6]) / (1 − soft[0])`, weight `1 − soft[0]`; rows with `1 − soft[0] < 1e-12` skip the division and take zero weight | (1), including the skip rule for near-zero-weight rows |
| D3 | STOP when fallbacks exceed 1 % of the prediction pass's model calls, replay calls excluded; attempt 2 only after a recorded infrastructure STOP of attempt 1; no third attempt | (3): at most two attempts |
| D4 | "8 held device-hours"; `reporting_threshold_held_device_hours: 8` | (2): 8 cumulative held device-hours. The note field accumulates by construction |
| D5 | Empty RTX 6000 Ada preferred; a shared one only with free memory ≥ max(34 GiB, preflight peak + 4 GiB) at admission; floor bound in the note | (4) |

The remaining blanks are the ones expected:

- the 6,658-ID roster digest, to be derived and bound in the manifest;
- the preflight-derived cap ("proposed 256");
- the note fields `run_id`, `code_commit`, `code_review_commit`, `inputs_manifest_sha256` and
  `a4_amendment_sha256`, plus the signer.

These all belong to items 3–11 or to signing. `d75b69fb` also applies S1–S3 to the supersession draft, which is
outside this check: the full exact key block, the A4 module and prerequisite-checker pins, and the train/dev
sequencing clause.

## 3. What to sign

**Accepted amendment bytes.** `docs/r1/proposals/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261210.md` @
`28adcf51`, sha256 **`13dce2d28c47ad2e06b95511631dd682a74ae4fba24362dac166dc956a09ff6b`**.

**Publication.** Follow the post-freeze precedent:

- publish to `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md`;
- change only the "**Unsigned.**" header line to a signed header that names this draft digest and the commit;
- compute the published file's SHA-256;
- write it into the R1-A4-SUPPLEMENTARY-FREEZE row exactly as proposed in §3.

**Author's signature line (Chinese):**

> 签 R1-A4-SUPPLEMENTARY-FREEZE：按审阅批准 A4 分阶段冻结修正案（草案 docs/r1/proposals/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261210.md，sha256 13dce2d28c47ad2e06b95511631dd682a74ae4fba24362dac166dc956a09ff6b，writer 28adcf51），发布时只改签署头 + 推 main

This signature authorizes neither the A4 run nor the code-pin supersession nor any release. Each needs its own
signed row.

FINAL VERDICT: ACCEPTED @ 28adcf515eabb74ede48a872953d5f507d19d746
