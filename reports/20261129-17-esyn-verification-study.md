# local/20261129-17 — E-SYN verification-value development study

for: coordinator

- **Result.** Both NF/NI fixed-price checks matched on all 32 pairs. In the hard-cap world the sequential mean gain at the anchor was 9/16 versus 3/8, a paired gain of +3/16. Before-E delivery gives +1/8, q = 5/8 gives +1/16, and q = 1 gives +7/16. Cost two, delivery after E, q = 1/2 and the q = 9/16 tie all give exact agreement. The archived population distributions include negative individual paired gains.
- **Base and delivery.** Published base `76f7d6055d4486c508dd6fe1e8d8dd135d088bef`, dispatch `0842a7cb34ae49b1792c396df63a33405713d7a1`. Branch `local-20261129-17-esyn-verification-study` @ `521437955e2c9e92dff2a0dee95206d250a60ad2`. [Study record](https://github.com/dowlingwong/Agent_paper_B/blob/52143795/paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md)
- **Review.** Fresh tier-E **ACCEPTED** at content commit `36ea7f2093611d91e8649baa01a86cc2158e7fcb`. The reviewer independently reconstructed all 640 actions, charges, delivery histories and scores from the declared seed law and checked the full set of archived summaries. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/52143795/docs/r1/reviews/PAPERC_E_SYN_VERIFICATION_STUDY_REVIEW_20261129.md)
- **Tests.** Three focused Paper C tests passed. The serial full-suite comparison yielded 5,117 passed, 148 failed, 152 skipped, 6 errors and 71 subtests passed on each checkout. All 154 failure and error IDs match. The base shell wrapper failed while reporting its exit status after pytest. The comparison uses the complete pytest logs, including both final summaries. `git diff --check` passed. [Full-suite failure/error IDs](20261129-17-esyn-full-suite-ids.txt)
- **Decided alone and next.** Used exact fractions and stored the public action traces separately from the oracle summary. Ran 320 pairs and 640 trajectories once on the desk. The paired distributions describe uncertainty within the specified finite world. Local submitted zero remote jobs. Coordinator publishes the reviewed development deliverable. A real-node extension needs its own author decision.

| Object | SHA-256 |
|---|---|
| Published proposal with review minors | `7ffa5ad3e3aee61904037fba5e072d3c16777fff17a2ea306289c6e87d201960` |
| Simulation and exact policy source | `f5fb489c34d7c032e90c80c41ac304ac93d1cca8569041b99a7d3d34269af9a7` |
| Paired summary | `4cce14b6e871cae47041b9307ed9ceee558cd890333881ac97d03b90b92ab780` |
| Public paired traces | `39c09f8f7cfbb5d8c702aab9ee67177aee923c36981e1c399de4bcffbcf42011` |
| Independent review | `3baf96dac7cf91fd05e83b3ac16dc9b651acbd00f7043be4948d3071dac7cb77` |
| Full-suite failure/error IDs | `9b50b7e498c66e0a805c5d5459c6896fc29019fcefdf022167269a14ce78b473` |

Full-suite command was `python -B -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`.
Both runs used the same Python 3.12.8 environment, pytest 9.2.0, Torch 2.15.0, PyArrow 26.0.1,
LightGBM off the path and harness `9bb416805175149eb87b71f28d77530572aa4bce`. Base and tip ran
serially with fresh temporary directories.
