# local/20261216-13 — Lightning readout: bound identifiers, chat-template mode, known-answer check (tier 2, small)

for: coordinator / compute

## Stated before the work

- **Task ID.** `local/20261216-13` (tier 2, small; taken after the `-12` delivery). **Pause and holder.** No `.work-edits/paperbc-flow/PAUSED`; `ENABLED` present; `COORDINATOR` names session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING.
- **Base SHAs at start.** `origin/main` `e41a7e30f0d125fbfb6da0b438b1da73b7b80b3f` (the card's stated base; `origin/coord/coordinator` later advanced to `67002a396` with card `-14`, not changing this base); `origin/coord/local` `09c0f507ad85a388bbe4e838a1e1b9f321577168`.
- **Next action stated before the work.** Fix `LightningReadoutAdapter` rendering/binding and add the shared known-answer check, test synthetically, run affected tests and one matched full suite against the `e41a` base, push the remote task branch and report.

## Result (five lines)

- **Delivered on remote task branch** `local-20261216-13-lightning-readout` @ `a534a04e62a46f17d6f487366e7775d8f454c45b`, based on `origin/main` `e41a7e30f`; pushed and advertised SHA verified. No local branch was created; no real model, tokenizer, service, scoring, protected input or remote job ran.
- **Chat template is needed (chosen mode is part of the binding).** Nemotron 3.5 Lightning is instruction-tuned: its card's Prompt format is `<|im_start|>system...<|im_start|>user...<|im_end|>\n<|im_start|>assistant\n<think>` and the pinned vendor metadata carries `chat_template.jinja` sha256 `58933db77d3099b4f78c55a38347a72e1ea05b97d6bd8f38775303dc0194e0a9` (`docs/r1/reports/exam_phase1_20261026/vendor_metadata.json` model 8; `docs/r1/reports/exam_phase2_20261026/nemotron35_30b_a3b_quant_README.md`). `LightningReadoutAdapter.bind` now defaults to `input_mode="chat_template"` and requires `render_chat(user_text)`; `raw_prefix` is accepted only as an explicit recorded alternative. The binding records `input_mode`, `identifiers`, `prefix`, `prefix_token_ids`, `category_token_ids`, and for chat mode the extracted `chat_template_prefix`, `chat_template_suffix` and `chat_template_sha256`; missing/contradictory mode or wrapper fields are refused.
- **Options and prefix boundary fixed.** `_render` lists each bound identifier exactly once next to its category (`<identifier>: <option text>`), refuses an identifier that is not listed once there, and ends the model input with the bound prefix. `bind` verifies the rendered chat-template input ends, token for token, with `prefix_token_ids`, and that each identifier is the single next token (so the next token is the bound identifier). Tests assert the tokenized prompt's final ids equal `prefix_token_ids`, the identifier/category pairing, and that permuted identifiers map back to the same category.
- **Known-answer check added for every M1 adapter.** `known_answer_check(adapter, transport, *, binding=None)` (also exported as `adapter.known_answer_check(...)` on both structured and Lightning adapters) sends three obvious-answer requests (expected categories 0, 11, 1), requires exactly three requests, finite normalised 12-vectors, distinct vectors across the requests, and the expected top category. It refuses wrong answers and equal vectors, and catches a fake model that always prefers one letter/category. Prompted by three synthetic requests with obvious proposal text; no model run.
- **Files changed (sha256).** `r1/c3/m1_adapters.py` `bc3cbebb8c6bd5749c1caef508746b9fffaf0ba4d47dc1d0213a0016393f3621`; `r1/c3/m1_model_adapters.py` `83cada4145a8ba7b91c2e231d6ea2facce8332fcf62505548d9cfe99acdd69bb`; `r1/tests/test_m1_model_adapters.py` `3c967161b4331f532e57d386e76be418f5851ad9f8d4f046711a09f28879eedc`.

## Tests and review

- **Affected tests.** `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_m1_adapters.py r1/tests/test_m1_model_adapters.py` → **22 passed in 0.58–0.90 s** on both the normal harness and released D3b harness (`9bb41680`), Python 3.14.5 venv `venv-bc-20261216`. New coverage: chat-template binding/rendering, final token ids = prefix ids, each identifier once next to its category, permuted identifiers map to the same category, refusal of missing/nonlinear/chat-less binding and malformed identifiers, known-answer pass, wrong/equal-vector refusal and always-one-letter fake model caught.
- **Matched full suite on final code `a534a04e6` against base `e41a7e30f`.** Base receipt from this round: **138 failed / 5,336 passed / 164 skipped / 56 errors / 61 subtests passed in 1,269.72 s** (`.scratch/card12-suite-20261216/base-e41a7e30f.log`, sha256 `29a8541da26247389460b86f2214dcaefdb23c6ae4a252fe1dfe9862fa71ad0c`). Final: **138 failed / 5,339 passed / 164 skipped / 56 errors / 61 subtests passed in 1,256.48 s** (`.scratch/card13-suite-20261216/final-a534a04e6.log`, sha256 `e9230c8738f360089bc229ec0938244851129a771dab36c997aaa26dd486be17`; job `bash-c900f0ba46134e04`). Sorted FAILED/ERROR IDs identical: **194**, sha256 `e9230c…` log / same 194 ID set as base (`base_fail_ids` sha256 `ba6c4a98…`), **new 0, missing 0**; the +3 passed are the new tests.
- **Review verdict.** Tier 2: no Science review, formal review loop or author signature; Coordinator technical acceptance owns the verdict. No frozen/pinned file, PLAN row, D.3c item or existing STOP was changed.

## Compute handoff (Lightning rerun)

Use `r1/c3/m1_model_adapters.py` at `a534a04e6`, base `e41a7e30f` (or the accepted tip named by the Coordinator). Bind with the model's own tokenizer chat template, then run the known-answer check before scoring; any refusal is a coverage/interface result, not a silent re-bind:

```python
def render_chat(text):
    return tok.apply_chat_template(
        [{"role": "user", "content": text}], tokenize=False,
        add_generation_prompt=True, enable_thinking=False)
identifiers = {i: " " + chr(ord("A") + i) for i in range(12)}
binding = adapter.bind(
    enc, prefix="Forecast category:", identifiers=identifiers,
    reasoning_mode="chat_template_enable_thinking_false",
    input_mode="chat_template", render_chat=render_chat)
M.known_answer_check(adapter, transport_after_model_load, binding=binding)
```

`render_request(prompt, binding)` now renders the options with the bound identifiers and ends each request prompt with the prefix; encode `request["prompt"]` with `add_special_tokens=False` and read the next-token logits at `binding["category_token_ids"]` exactly as before. If the real tokenizer/chat template does not place `prefix_token_ids` at the end, `bind` refuses and the prefix/identifier strings must be reconciled before any run.

## State, slots, jobs, next

- **No active Local job; no remote job/submission/billing ID created or changed.** Full-suite job `bash-c900f0ba46134e04` completed. No idle report or extra push.
- **Slots on release.** Task slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` is clean/detached at full SHA `a534a04e62a46f17d6f487366e7775d8f454c45b`, `--check-reuse` passed; matched base slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-base-20261213` is clean/detached at `e41a7e30f0d125fbfb6da0b438b1da73b7b80b3f`, `--check-reuse` passed. Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` (detached, previously at `09c0f507ad85a388bbe4e838a1e1b9f321577168`, `--check-reuse` passed) carries this report on `coord/local`; dependency: Coordinator acceptance/publication. No worktree was added/removed/pruned; local branches **20/20**, worktrees **321/32**. Suite-generated ignored caches preserved outside slots (`.scratch/preserved-pycache-20261216T102806`), not deleted.
- **Inherited temporary local name.** Assigned local worktree remains on `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` with old WIP preserved/untouched; no other inherited local name.
- **Next.** Local takes the new P0 card `local/20261216-14` (pilot driver fixes) first, as the refreshed queue orders; `a534a04e6` is ready for Coordinator technical acceptance/publication after the -14 fixes.
