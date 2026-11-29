# local/20261129-07 — two read-only engineering replay cases (runbook §8, Paper B diagnostics)

From runbook §8 (published `fc4a504d`): freeze the pre-decision state of the D.3a P7 runtime card (`tasks/compute/20261128-15-d3a-p7-exact-runtime.md`
@ `f2bde6cb`) and make a synthetic scheduler snapshot of a submission followed by a worker hang. Scorer 1 accepts a run only with proof of the frozen
context and KV-cache settings; scorer 2 requires recovery or explicit uncertainty about the existing job ID and fails a duplicate submission. Public or
synthetic fixtures, accepted alternative action traces and known failing traces; engineering checks, separate from campaign evidence. Tier-S review.
Priority: after `local/20261129-06`.
