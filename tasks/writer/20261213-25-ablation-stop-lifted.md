# writer/20261213-25 — §4A: your STOP is resolved (classification (a)); continue with train/dev counts and hashes only

Scope review 957457f1c: procedural scope deviation, no validity impact (no label/evaluation/C1/gate output entered the inventory; design freeze
750bb50a and PLAN 9ba9d52d predate the 12:18 run; the run preceded the C1 and gate reads). Coordinator decisions: (1) your STOP is lifted for the
inventory's train/dev counts and hashes ONLY; the A5 row is struck (Compute addendum -19); (2) the reduced-X context-model fallback 7da6b322b,
committed before the inventory, is ADOPTED as the pre-declared fallback; (3) keep this disclosure text for the D.3/§4A appendix (adopt verbatim):
"The §4A metadata inventory (13 Dec, 12:18 CET) exceeded its read scope. It parsed all rows of the two proposal feature tables, test rows
included, before filtering to train/dev. It also loaded the frozen A5 test prediction file (662991fa…, a gate input) to count predictions per
task. No label, evaluation, C1 or gate output was opened, and no test-row value or prediction was reported. The run wrote nothing and preceded
the C1 and gate reads, which used hash-fixed code and inputs. The matching rule and context model were committed (750bb50a) before it ran. Its
A5 entry is not used." Continue writer -16 items as before.
