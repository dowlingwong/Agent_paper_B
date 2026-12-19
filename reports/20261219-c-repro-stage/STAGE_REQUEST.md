# Stage request · C independent reproduction (Part 2) · 19 Dec 2026

Written by the Coordinator. Answers Science REVISE 20261219-c-stage (`reports/20261219-sci-packets/C_STAGE_SCIENCE_RULING.md`, option (a)). Kind: stage. No new direction, hypothesis, budget or protected access.

## 1. What runs

One Local process on the Mac CPU computes, independently, every SPEC v2 §4 quantity on the released oracle_v3 synthetic mixture. It then commits its outputs and their SHA-256 before anyone compares them. The Coordinator then compares them field by field with Compute's reference v2 through the frozen KEY_MAP.

## 2. Bound items (all frozen by this request)

| Item | Binding |
|---|---|
| Specification | `reports/20261219-c-repro-stage/SPEC.md` v2, SHA-256 `6dc80eef6ce2c537eb604a9592037b0667c590b2695f585fa8bb686022b9d04f` (coord/coordinator) |
| Released inputs | SPEC §1: the 13 oracle_v3 files on research main 66f9a4c13; Local's `input-check` verified 13/13 hashes, 128 fit digests and 272,000 recommendations matching `predictions.jsonl` (output SHA-256 `f74c8de5182480705352879f7af1f182c5e13655e4cc26482030f08297af3811`). Lock SHA-256 `24b73344d68c97b08d9dd9f7bd76b91382318943b4b59f98552f35c474468169`. |
| Local implementation | branch `local-20261219-73-paperc-independent-reproduction` @ `2e916b4eb65b140f416ee8fc8f373808ed7e918f`; `r1/c3/paperc_repro.py` SHA-256 `3cd9653103af6356746ed9640ce8187835123f88fd1a4a293c12d0a27a429132`. It imports only the Python standard library (argparse, hashlib, json, math, sys, collections, decimal, fractions, functools, pathlib), with no Compute scoring routine and no reference file. Tests `r1/tests/test_paperc_repro.py` SHA-256 `294195468756f2f83969d5182fbfe906b4ad8e85d4dfd0ec9d293b73b8461660`: 6 toy tests pass. |
| Output schema | `reports/20261219-73-output-schema.json` at 2e916b4eb, SHA-256 `e3668ce2b7b23cf2b324ae541ebcfdbb09a21b172a84406032b46cc10eda855d` (keys and meanings only) |
| Command | In a clean detached checkout of 2e916b4eb with a fresh TMPDIR, using the pinned venv Python 3.14.5: `PYTHONDONTWRITEBYTECODE=1 python -B -m r1.c3.paperc_repro run --root . --out <fresh>/paperc_repro_outputs.json`. The command prints the output SHA-256. The log is kept. |
| Reference | `coord/compute` @ `6a5ec2981fba8591fc4e0d81b851944c6aae7d18`, `reports/20261219-69-addendum-5-reference-v2/reference_outputs_v2.json`, SHA-256 `d272ce3d4469125264d8b04e6bfd638965f478b0fbddb77b7d5cd1a77ab75868`; script `make_reference_v2.py` `56149d46cb7c3ff04ef60b5c5ee22de3813b96d75e4f4abd670a3b0900e81830`. Both are checked against that directory's SHA256SUMS. |
| Questioned −69 digest (ruling item 1) | Resolved. `design_69_add3.py` at 6a5ec2981 hashes to `e60b7d46dfe2c0bb4da0daeb91d00887cbd4c6cbd274dd1e5781e99c48de1144`, which equals its directory's SHA256SUMS. The earlier report value was a transcription error, recorded in Compute's erratum (`reports/20261219-69-addendum-4-digest-erratum-and-reference-outputs.md`). |
| Key map | `reports/20261219-c-repro-stage/KEY_MAP.json` (this commit): 2,477 entries covering SPEC v2 §7.3 for every level, rule and group, the 32 per-seed fitted values per group, derived intervals and checks. Every reference path was verified to exist. Comparators: exact Fraction equality, declared sums or differences for `switch` and `other_agree`, and 9-significant-digit rounding for the derived-interval decimals only. Category definitions were checked against both codes: discard-on-zero, signed gain, missed gain, ties, and the C_t = 0 cells. Fields outside §7.3 are listed on each side as not compared. |
| Comparison rule | SPEC §5 and §7.5. Every entry is evaluated. A missing or unparsable path counts as a failure. Any substantive mismatch fails the reproduction pending reconciliation. Every discrepancy, missing cell and failed attempt is kept and published. There is no exclusion and no outcome-driven retry. |

## 3. Resources, attempts, STOPs (ruling item 4)

- **Resources.** Mac CPU only. No GPU, host or remote job, and no shared host, so no CPU admission rule applies. Hard cap 15 CPU-minutes; measured prior use was 52 s plus 147 s.
- **Attempts.** One attempt. One retry is allowed only if the process dies for an infrastructure reason before it writes outputs.
- **STOP conditions.** STOP on any of:
  - an input hash mismatch;
  - an ambiguity in SPEC §2;
  - reaching the cap;
  - any need to open a file outside SPEC §1;
  - Local seeing the reference or the key-mapped comparison before its outputs are committed.

## 4. Order, evidence, publication and checks

1. **Local runs.** It commits the outputs, their SHA-256, the command, the environment and the log to `coord/local` before any comparison.
2. **The Coordinator compares.** It runs a comparison script that implements KEY_MAP exactly and publishes a per-entry report: pass/fail counts and every mismatch.
3. **Science gives the single result verdict.**
4. **Publication.** Only after the verdict: research main receives the code, outputs, comparison report and stage record, and Writer may use Science's proposed wording.

**Responsible checks:**
- **Local:** input hashes and the run.
- **Coordinator:** binding, comparison and publication.
- **Science:** stage and result verdicts.

## 5. Asked of Science

ACCEPT this stage as bound, or name every remaining blocker at once.
