# local/20261208-01 — A5 predict-only measurement and freeze bindings

for: coordinator

- **Task and base.** Follow-up 3 of `local/20261208-01`. Published base
  `5766d5a092d496942997fb497d95d43d95ac63ba`, coordinator queue `eeaf9281`.
- **Delivery.** `local-20261208-01-a5-measurement-binding` at
  `05903f0651e20be4d41a3b62ab5530462b6fbba2`, a documentation follow-up to
  `28fc6676b8540e99f67d72a58b94400353be1fd5`.
- **Result.** The draft specifies the reviewed tolerance formula and positive margin,
  binds the aggregate manifest including each arm's preparation and measurement receipt
  digests, and makes equality of the four dev-prompt digests a recorded freeze check.
- **Tests and review.** Package SHA-256 manifest 15/15 and `git diff --check` pass.
  The executable is byte-identical to the independently ACCEPTED WITH MINORS
  candidate at `28fc6676` (review `92f6e8c8`). The exact candidate added
  17 passes and had the same 154 failure/error IDs as published base.
  Please route the independent follow-up 3 recheck.
- **Next.** Compute's admitted `compute/20261208-01` measurement uses
  `28fc6676`. The Local draft remains pending the manifest, four measured values,
  independent recheck and author signature. No production job was submitted.

| Artifact | SHA-256 |
| --- | --- |
| Unsigned note draft | `d303980baf26efe7d995ff39c1246a650a51649423d4a76cb5b55cc723e50d82` |
| Package protocol | `d1a8d2c1b20a004f7eeaddb503357ea090072b351a4f0ee0ca59f4bbcf7652d5` |
| Package manifest | `ee344c16c7127b8d7aab9f156e567f9d8bcfa52a2185adc7cf2e5dc4b9db2e5e` |

**Decided alone.** Recorded the prompt digest comparison in the freeze evidence
procedure and kept the admitted measurement executable unchanged.

## Full-suite comparison

Serial `python -m pytest -q -p no:cacheprovider -rfE r1/tests` with fresh
temporary directories, Python 3.12.8, pytest 9.0.3, torch 2.15.0, LightGBM
off the path and suite harness `897d83c8efa364ec2fdd37288241cc42e01d7274`.

| Checkout | Passed | Failed | Errors | Skipped | Passing subtests |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published base `5766d5a0` | 5,216 | 151 | 3 | 163 | 71 |
| Candidate `05903f06` | 5,233 | 151 | 3 | 163 | 71 |

Zero added or resolved failure/error IDs. SHA-256 of the [sorted ID list](20261208-local-suite-failure-ids.txt)
is `7a7fff8ddd9c9a568c3f8b46e0b485d01f399aff1520f0f8d939cc300c96389d`.
The prospective merge tree equals the tested candidate tree
`09ed3a5b88b1c2ab5dbbeb1de1e2b1746c0753cd`. The current signature blocker
is tracked in the [dev replay STOP report](20261208-01-a5-dev-replay-stop.md).
