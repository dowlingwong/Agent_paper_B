# Local round close after the P.4 grid review

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Published base** `b9a8c6120bf8465f5019e6aad10f261c56dfb925`.
**Queue** `2439a17c1842594a80fa6f840c4c26c321b3b29e`. **Report parent** `23b3547636ceb5c306fae2d2474a26bb3965032d`.
**Delivery branch** `local-report-20261207-queue-2439a17c`, whose tip includes the queue recheck below.

- **Local idle.** The queue delta updates Compute's P.4 status. The latest Local Kev and Gemma desk units are published in `f8c632f6`, the Kev CPU follow-up is published in `19c40f6b4`, and the Paper C support and precision design is published in `1afcfd84c`. The latest Compute and Writer reports carry no new Local handoff. [Queue][queue] · [Previous round](20261207-36-local-round-close.md)
- **Houseprice complete.** The exact `for: compute` handoff ran as `tasl2-cpuset-mlgym_houseprice-20261128`. All three independently accepted sealed attempts on CPUs 0–7 matched the TASL-2 G.1b reference bit for bit. Their maxima were 3.810, 3.858 and 3.848 seconds against S14's 9.486-second ceiling. [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Compute PASS][cpu-pass]
- **Compute P.4 grid complete.** `compute/20261207-04`, run `trackp-p4-p2-a5-20261206-a`, sealed 396/396 cells, including the seven ratified retries, and finished selection and calibration for ten folds. Compute reported 116.968017 held device-hours and 82.693946 step GPU-hours for the grid. Final grid tip `79e9c48d5abb6d983aef0f46a47003c8f008a411`. Independent tier-E verdict **ACCEPTED WITH MINORS** at `a62f476d19f55eb310b8b915249fe1e6ce24519c`. [Compute report][compute] · [Independent review][review]
- **Compute P.4 learning running at the last owner checkpoint.** Two driver-path STOPs consumed zero fit attempts. The host-side fix passed the 8-candidate, 72-cell lane smoke. Learning tip `2ead6f4daa3126e920f66436c8072cf140310ead`. Check Ada tmux `p4p2-learning-retry2-20261207`, pane PID `404799`, started `18:33:40 UTC` on GPUs 0–7, and its `learning.status`, `learning-done.txt`, `learning-failures.txt` and `LEARNING_GLOBAL_STOP` via Compute. The 72 cells are fresh `attempt-01`. The final learning receipt and its independent review remain due. [Compute report][compute] · [Independent review][review]
- **Gemma waits for Ada.** `compute/20261207-03` passed fresh preflight and both smokes at `1905109ede59f2312b159ceb39debd4fb6a2dde4`. At teardown campaign key `gemma-context-cifar10-20261207` was unused. Compute rechecks the key, pins and two free RTX 6000 Ada cards after P.4 releases them. Deepthought and TASL-2 were idle for Paper B. TASL-7 was free and has no eligible card. Check its next occupancy sample around `22:46 UTC`. Latest pool report listed zero Paper B HTCondor jobs and Paper A `760193.0` held. [Compute report][compute] · [Gemma card][gemma]

## Checks and next dependencies

The published P.4 spec commit `4b79adc34be97353213ea36217c6b3340f44c43f` verifies against the project SSH allowed signers. Local checked ancestry, the Git-tree manifests and report whitespace. These were desk checks on a report-only round.

| Record | Manifest SHA-256 | Checks |
| --- | --- | --- |
| P.4 grid final | `96ba9a69af879526cc19d05f68b171b7ca91c5177a797a6b328b244a79d8e074` | 6/6 in Git |
| P.4 learning fix | `752d163e0ac887d52d292c5a8a3bb99d0d11b1c5ef3d034c0067fc1bc5ab04a2` | 35/38 in Git, all present files match |
| Gemma fresh preflight | `447fa393d4c410abc0e0b20a756a12177817285e0d2033233baab1dc8fd5ab03` | 17/17 in Git |

The learning-fix tree confirms independent review MINOR-2. Compute owns recovery of the original files and receipt update. Expected SHA-256 values below are from its existing manifest.

| Path within the learning-fix record | SHA-256 |
| --- | --- |
| `captures/run.learning-stop-20261207/learning.log` | `69aff60857e9a6766546f32007729ed1dca2f7bbcc04f0c0c0a1193a4b46181a` |
| `captures/run.learning-stop-attempt2-20261207/learning.log` | `19b1b5b76ce4f654c06cb56180c3733c7e07f9c657089017e0d21ad8b3f26cf0` |
| `captures/smoke.out` | `dd91e1ba5ba5e6d6b52e8df0893e46dd6bac5c855de70719aa0c7b8843d375af` |

Before the arms freeze, Compute must supply hash-matched selection and calibration records for independent recheck, the private artifact-tree seal, outstanding fold build receipts and the learning readout. Local can bind arm pins once the accepted inputs and coordinator card arrive. Freeze still needs the required secondary artifacts and amendment bindings. The gate awaits the accepted freeze, explicit test/evaluation releases and proof checks. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority. D.3c, HPO-REF and further Paper C collection retain their separate stage prerequisites. The G.5 monitor and repeat list await signed disposition and routing. Additional audit hosts await admission, CPU attestation, a signed addendum and re-review. [Readiness sheet][readiness] · [Independent review][review]

Other checked SHA-256 values: signed P.4 spec `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac`, signed note `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409`, published PLAN `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee`, runbook `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` and coordinator STATE `a5a3273d2ae377bcec3f93cdb075d82895614c4a93c30428e010b6626a1b1e15`.

**Decided alone.** Used isolated Git metadata inside the assigned worktree because writes to its linked `FETCH_HEAD` are denied. Left the parked G.5 expansion edits in place. Host state is from committed owner reports. This round submitted zero jobs and recorded zero new Local STOPs. Previous Local test counts and independent verdicts are in the linked handoffs. Next round fetches the queue and takes the first ready Local card.


## Queue recheck after delivery

The coordinator published the reviewed P.4 grid records in `ef70aa72676a5abd667b4401317fc4fabdf00694` and advanced the queue to `9065339290e9e3d13f6a1fdd1b2d7e02290d5e12`. It assigned `compute/20261207-06` to deliver the exports, seals, missing captures and learning readout. Local prepares the reviewed `trackp_p4_arm_pin/` entries after the independent recheck of those inputs. The updated queue adds no Local card. The signed PLAN, runbook and canonical files listed above are byte-identical across the two published bases. [Updated queue][queue-next] · [Compute export card][exports]

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/2439a17c1842594a80fa6f840c4c26c321b3b29e/STATE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/7f8edc7e669e057481a5d728217dc34cccb49e4b/reports/20261207-73-p4-grid-final-learning.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/a62f476d19f55eb310b8b915249fe1e6ce24519c/docs/r1/reviews/P4_PHASE2_GRID_RECORDS_REVIEW_20261207.md
[cpu-pass]: https://github.com/dowlingwong/Agent_paper_B/blob/e48bb63d9655934355794bb33def8fb19aff3c48/reports/20261128-04-houseprice-cpuset-pass.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/2439a17c1842594a80fa6f840c4c26c321b3b29e/tasks/compute/20261207-03-gemma-context-pilot.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[queue-next]: https://github.com/dowlingwong/Agent_paper_B/blob/9065339290e9e3d13f6a1fdd1b2d7e02290d5e12/STATE.md
[exports]: https://github.com/dowlingwong/Agent_paper_B/blob/9065339290e9e3d13f6a1fdd1b2d7e02290d5e12/tasks/compute/20261207-06-p4-grid-exports.md
