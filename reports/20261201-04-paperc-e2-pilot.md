# local/20261201-04 — digits E2 relevance pilot desk delivery

- Base `157888da3263048b33b7430b8bdbf98e18b8d986`. Task branch
  `local-20261201-04-paperc-e2-pilot` at
  `35d8b0595fe12b2a7393331a62d63609c4cd379c`. Executable pin
  `d7d1d02165f5bab594b11b72539b616cc69a3678`. Harness pin
  `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`.
- Desk deliverables cover the 60 guarded digits roots, fixed E2 policy,
  exclusions and forecast coverage, CR1/Wilson bands, paired K = 10
  stakes, cluster bootstrap, seed disjointness, resource admission and
  seal handling. The runner enforces 4,800 calls and 13,860 CPU
  executions over a fresh serial roster. No pilot job was submitted.
- Tier E **ACCEPTED** at reviewed note tip
  `5702b91d9969530c6e2da39350ad985dceb628a1`, with the exact code/spec
  bound in the independent review. The branch tip adds the review and
  fills its SHA in the unsigned note.
- Focused tests passed 33/33. The full baseline and task suites have **zero new failure or error IDs**.
- Next after the coordinator verifies the delivery, Compute checks the
  draft bindings on deepthought2 and the ucrtasl Ada route in a Paper B-safe
  window. The receipt must include watcher failure handling. The author
  then signs the separate launch authorization before the coordinator
  publishes it. The paired-fork component needs a later author decision.

## Exact SHA-256 bindings

| Artifact | SHA-256 |
|---|---|
| Draft spec | `4d484fc61835fb308b8e6fe5b184a8eeacb1c135cd5297922bb1dd3911c2deb4` |
| Seed registry extension | `de958af79eb73647f795305bcfe5a309ef55116fafc1d6f2cb25eeb7a2cdc68f` |
| Expanded seed manifest | `c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265` |
| Pinned digits starting config | `213559b90437efe6307b898091cb9b8d0c9efd93a02a45334014ce3588916d0c` |
| Independent review | `5ea28b1e019e644ec7388aba46241ba10c9dffbd27665eb761a13f8127475db7` |
| Unsigned authorization draft | `7800789ef27f5faaad7dbfd63f147d024f44de9e82e9806bc3387bab170779bb` |

[Spec](https://github.com/dowlingwong/Agent_paper_B/blob/35d8b0595fe12b2a7393331a62d63609c4cd379c/docs/r1/proposals/PAPERC_DIGITS_E2_PILOT_SPEC_DRAFT_20261201.json) ·
[Review](https://github.com/dowlingwong/Agent_paper_B/blob/35d8b0595fe12b2a7393331a62d63609c4cd379c/docs/r1/reviews/PAPERC_DIGITS_E2_PILOT_REVIEW_20261201.md) ·
[Unsigned authorization](https://github.com/dowlingwong/Agent_paper_B/blob/35d8b0595fe12b2a7393331a62d63609c4cd379c/docs/r1/authorizations/PAPERC_DIGITS_E2_PILOT_AUTHORIZATION_DRAFT_20261201.md)

## Tests

Ran `python -m pytest -q -p no:cacheprovider -rfE r1/tests` sequentially
with fresh temporary roots, Python 3.12.8 and pytest 9.0.3 in the same Mac
environment, LightGBM absent and the suite harness at
`897d83c8efa364ec2fdd37288241cc42e01d7274`.

| Checkout | Passed | Failed | Errors | Skipped |
|---|---:|---:|---:|---:|
| Base `157888da3` | 5,079 | 207 | 3 | 165 |
| Task tip `35d8b0595` | 5,079 | 207 | 3 | 165 |

Both runs also report 71 passed subtests. The 210 failing or error
identifiers are byte-identical after sorting. **Zero new failure or error
IDs.** Sorted ID-list SHA-256
`04ecf0952971d6dddd51402c39cc73ad56e9f8bc5166aa0b904a101f5c71196d`.
Base log SHA-256 `2fff8d8d12d5eff1123ecbdd9dd574a16c5a27733df8430fbb2ea1c4c9694be0`.
Tip log SHA-256 `3c4ba3f1e1a2364f43d07177f99fb1aa8087a0956e8ffff79fd4dd0c12544f89`.

On the executable Paper C harness pin, the pilot, registry and relevance
tests passed **33/33**, including the synthetic full-budget root and
colliding reservation. The independent reviewer separately passed the nine
new tests. The final binding check re-expanded the manifest and verified
the seven spec artifact hashes, exact reviewed code/spec bindings and
unsigned authorization. `git diff --check` passed.

## Queue after delivery

- **Local idle.** Fetched after pushing and checked dispatch
  `fac64ea6ddcfe5fe6f12c553d58367deadcb6060` and the report branches.
  The three preceding December 1 Local deliveries are published. No other
  ready Local card or incoming Local handoff is present.
- **Running elsewhere.** Exact Houseprice CPU-set repair and three-attempt
  acceptance are already published. Compute sealed the G.5 Houseprice
  `campaigns-wave1/attempt-1` and last reported 30/430 successful rows in
  `audits-wave1/chunk-0/attempt-1` at 14:16:26 UTC. In the next round,
  check TASL-2 session `g5-a2-mlgym-houseprice-a1-20261201`, launcher PID
  `95309`, audit PID `95625` and the wrapper exit/seal. Compute owns
  `compute/20261128-24`. Autoresearch and the four addenda follow G.5
  order. [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/67025dc12cea2bfd7620439d9a3b60918bc46e6c/reports/20261201-22-round.md)
- **Blocked.** E2 collection depends on the live Compute binding receipt,
  separate author signature and coordinator publication. T1 train/dev
  release waits on G.5 and admitted-addendum seals, accepted pre-use coverage,
  the tails amendment and the exact-roster release. A3 and P.4 phase 2
  wait on the release receipt. Arms freeze and formal D.3b smoke follow the
  sealed fits. HPO-REF awaits its signed launcher. The shared-card repeat
  proposal and additional G.5 audit hosts retain their author and placement
  dependencies. No action was taken on these pending items.
  [T1 binding delivery](20261130-10-t1-release-bindings.md) ·
  [Coordinator queue](https://github.com/dowlingwong/Agent_paper_B/blob/fac64ea6ddcfe5fe6f12c553d58367deadcb6060/STATE.md)

Decided alone to isolate Git metadata after the assigned checkout's
`FETCH_HEAD` write was denied, preserve the assigned worktree, add the E2
reservations as an extension to the existing signed seed registry, and
propose one worker on deepthought2 with the reviewed ucrtasl server identity.
The selected route still needs its live binding check. The author owns the
separate signature and the coordinator owns publication to `main`.
