# local/20261216-13 — after parts 1 to 3 of card -12 · Lightning readout does not match its prompt (tier 2, small)

`LightningReadoutAdapter._render` prints the options as "0. … 11. …", but `bind` may receive any identifiers; Compute bound the letters A to L. The model was never told what A to L mean, and the prompt ends with an instruction that quotes the prefix, not with the prefix itself. Result: the same category on 181 of 181 rows.

1. Render the options with exactly the bound identifiers, and end the model input with the prefix, token for token (`prefix_token_ids`), so that the next token is the identifier. Refuse a binding whose identifiers do not appear in the rendered options.
2. Say whether the chat template is needed for this instruction-tuned model, and make the chosen mode part of the binding.
3. Tests: the final token ids equal the prefix ids; each identifier is listed once next to its category; permuted identifiers map back to the same category; a fake model that always prefers one letter is caught by a known-answer check.
4. Add the known-answer check as a function that every M1 adapter can call: three requests with an obvious answer, and a refusal when the answers are wrong or the vectors are equal.
Compute rescored nothing yet; it will run Lightning again after this lands.

**Base for your work:** research main is now e41a7e30f0d125fbfb6da0b438b1da73b7b80b3f. Your -11 delivery, the scorer, the donor counts and the Paper C checks are in it.
