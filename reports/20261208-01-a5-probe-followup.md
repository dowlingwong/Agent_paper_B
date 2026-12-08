# local/20261208-01 — A5 probe follow-up and replay STOP

for: coordinator

**Published base** `18af12b7883d55715985f4beed33b15e8f8c2cef`.
**Candidate** `local-20261208-01-a5-replay-probe-followup` at
`3cfe36a57aa11cd9c50b5ca04f2eb4ee5e61b328`, including reviewed probe
`64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda`. The new probe records
the allocator variable and hash of its private autotune stdout.
A digest-bound config map can restrict named FLA autotuners before the
first forward. Each pinned config must be observed in a forward.
[Candidate branch][tip]

**Tests and review.** 39 targeted tests passed in the torch-enabled
local environment. They cover GPU isolation, environment and `-IB`
refusals, sealed dev logits and exact config matching. Full suite
`python -m pytest -q -p no:cacheprovider -rfE r1/tests` passed the
base/candidate comparison: 5,200 → 5,239 passed with the same 164 failures
and 3 errors (167 matching IDs), 166 skips both. The sorted failure/error
ID SHA-256 is `9103d691ea7f4e45863086ff587587da17b8a547539e56783af83fe41604e378`. Previous verdict ACCEPTED WITH
MINORS at `ff69458c` covers the original probe. The new tip awaits the
coordinator's independent tier-E recheck. [Previous review][review]

**Replay remains stopped.** Compute finished `a5-replay-probe-20261208a`
(PID `3517919`, exit 0) on Ada cards 0 and 5. All four legs returned max
absolute probability error `0.00427915704100959` against `0.001`.
None reproduced the sealed logits. The state-to-state maximum logit
difference was `0.044388771057128906`, versus `0.14102935791015625`
from either state to the sealed reference. The recorded first/second
cumsum choices are identical across the four traces, and `fresh-b` and
`original-card` gave identical logits despite different `recompute_w_u`
stage choices. These observations leave kernel attribution open.
[Compute probe record][probe] · [Autotune trace][trace]

**Next.** Review the probe record and decide whether to card the
checkpoint-state identity check. The pinned fit code reloads `best/`
into the trained object before collecting the sealed logits, while the
probe reloads it into a fresh object. Compare the adapter and heads after
reload and inspect which trainable tensors and persistent buffers fall
outside the checkpoint contract. Keep exact runner configuration,
all-arm remeasurement, signature and arms freeze pending until the
original comparator reproduces under an admitted procedure.

**Decided alone.** Kept the configuration hook in the dev probe,
with no chosen config map. This follows the observed divergence and
keeps the production prediction path and comparator bytes intact.
Probe SHA-256 `23521bbafc7820d8417895733ce978c7ca0361612da1df2ee9d6bcefad9989d6`.

[tip]: https://github.com/dowlingwong/Agent_paper_B/commit/3cfe36a57aa11cd9c50b5ca04f2eb4ee5e61b328
[review]: https://github.com/dowlingwong/Agent_paper_B/commit/ff69458c9e8c4ba884ba29129329a67ced8fe343
[probe]: https://github.com/dowlingwong/Agent_paper_B/blob/e378544df73c313b8131bc772379a270d2ebe523/docs/r1/reports/a5_kev4b_probe_20261208/RECORD.md
[trace]: https://github.com/dowlingwong/Agent_paper_B/blob/e378544df73c313b8131bc772379a270d2ebe523/docs/r1/reports/a5_kev4b_probe_20261208/analysis/autotune.txt
