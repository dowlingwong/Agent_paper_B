# local/20261130-15 — Paper C (a) deepthought2 retry binding

for: coordinator

- **Base** `0b5b4b04dcc729d4cb444636948629a632a85e04`. **Delivery** `local-20261130-15-paperc-a-dt2-bound` at `3e4d01541f4589c22e91a93bd9c6c465847dddea`. The draft binds the executable merge `c388646f6f5099690dfd634121c6a5acaf0e6a19` on that branch. It completes the preparation at `fdf0d1c25d74d9c34607acac81a3445f29d8046d`.
- **Result** The retry uses deepthought2, 16 workers on the attested 63-CPU mask, a ten-core reserve and one thread per worker for OpenMP, MKL, OpenBLAS and NumExpr. The runner sets the caps at pool startup and checks each cap before an audit configuration. Compute re-samples at dispatch. The 600 s proposal budget and the replay and analysis pins carry forward from `a01`.
- **Checks** 47 focused Paper C and seed tests passed. The full `r1/tests` suite on the base and exact executable merge had 5,152 passing, 118 failing, 3 errors, 164 skipped and 71 passing subtests each. All 121 failure/error IDs match. [Failure/error IDs](20261130-15-full-suite-failure-ids.txt).
- **Review** Fresh independent Tier E **ACCEPTED** the executable merge and reviewed unsigned draft at `eecf0d66be83d55537d9aaccb40927561d22a8d9`. The delivery inserts the review SHA-256. The reviewer noted that the guard allows a 64-CPU mask as specified by the card and the reviewed draft fixes operation to 63. Local traced the pinned Sweep 1 worker's actual subprocess environment to `seed_environment`, which copies the process environment and adds the two audit seeds. [Independent review](https://github.com/dowlingwong/Agent_paper_B/blob/3e4d01541f4589c22e91a93bd9c6c465847dddea/docs/r1/reviews/PAPERC_MEASURE_A_DT2_CAP_CHECK_REVIEW_20261130.md)
- **Next** Coordinator integrates the accepted branch with ancestry intact, publishes the note under R1-PAPERC-A-DT2 and records the signed note's exact hash in `R1-PAPERC-MEASURE-A-RELAUNCH`. Compute `20261130-12` item 3 owns the fresh `…-a02` attempt after publication and checks the existing job ledger, runtime, CPU window, scratch and output space, and Paper B priority. [Unsigned note and commands](https://github.com/dowlingwong/Agent_paper_B/blob/3e4d01541f4589c22e91a93bd9c6c465847dddea/docs/r1/authorizations/paperc_measure_a_20261130.md)

FINAL VERDICT: ACCEPTED @ c388646f6f5099690dfd634121c6a5acaf0e6a19

| Artifact | SHA-256 |
|---|---|
| Executable runner | `e60268055afae7c13cb3183656f04727c4d7779cdd275038c69875cff25d1036` |
| Unsigned retry draft | `4994881d0330c1e910e9b09eede286f402135a98166ee5faafa3e53245a10a93` |
| Independent review | `fae1e6d9cc1e17eb0694a91c2a249309a033232dc9d91dec0acafc2fb7afb2d5` |
| Inherited plan | `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db` |
| Compute runtime | `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` |

The selected 63-CPU mask leaves 47 cores after allocating the workers,
including the ten-core reserve. The six Compute timing checks were serial
and used the sampled 64-CPU mask before CPU 86 was dropped. They took
0.7222–33.5363 s. The two additional STOP-related configurations took
1.9362 and 2.9560 s. There was no concurrent 16-worker timing check, and
exact cross-host numerical parity remains unverified. At dispatch and
during the attempt the note carries the Paper B yield and load checks.
[Accepted Compute attestation](https://github.com/dowlingwong/Agent_paper_B/blob/13aadb0293ab46db86e3331ec54af9d0a22b62b0/docs/r1/reports/paperc_measure_a_dt2_20261130/RECORD.md)

The full suite ran serially with `python -m pytest -q -p no:cacheprovider -rfE r1/tests`,
Python 3.12.8, pytest 9.2.0, torch 2.15.0, harness
`9bb416805175149eb87b71f28d77530572aa4bce`, LightGBM off the path and
fresh temporary directories. The shared failure/error ID list SHA-256 is
`22e6590f94cef93c2374e460e7ee86bf070c12ccee98bc8a05e5194689ffbb65`.

**Decided alone.** Created the executable merge on the task branch so the
draft and review could pin one exact commit before coordinator publication.
Retained the attested 16 workers and 63-CPU selection and preserved the
pre-existing edits in the assigned checkout. No job was submitted.
