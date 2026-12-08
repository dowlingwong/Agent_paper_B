# local/20261208-03 — staged arms freeze Run II package

for: coordinator

**Delivery.** Base `c67cbd9dde1fb22af15564544f86ff143c65e0f8`, coordinator queue `6ec8881d6457750b1b5950a06510f15eb917a40a`. Branch `local-20261208-03-freeze-run-ii` at `dbc7dd15e91b52cc2952bee298c2fdd68fa0b141` supersedes the Run II instructions in the recovered-B draft at `d11dbd7d`. Both D.3b amendment fields now bind the published frozen A§13. The new supplementary check verifies receipt content, Qwen logit digests, dev prompt equality and full or held-out prediction coverage before the strict arms check. The author confirmation draft cites the additional reviewed hashes. The top-level draft code pointer was dropped. Each arm retains its code provenance and Run II captures the actual published checker commit. [Card][card] [Delivery][delivery] [Commands][commands]

**Checks.** All 40 static hashes and five D.3b package hashes passed. Published run B authority matched the committed launch capture. The actual published A§13 and two constants passed the committed metadata check and render round trip. A synthetic host run passed all 13 arms, 15 supplementary files, four dev prompt comparisons, both feature tables and all fold selectors. It refused stale authority, an omitted fold row, invalid probabilities, an excessive dev replay error and a tampered logit file. Shell syntax and `git diff --check` passed. The prescribed full-suite base run is in progress with the existing CPU PyTorch environment and LightGBM off the path. Candidate follows it serially.

**Review verdict.** The recovery at `9a56fd6a` and prior draft at `d11dbd7d` were independently **ACCEPTED WITH MINORS** at `201d6ab5cb930c67840d31d6196389405bf74d3d`. This branch addresses the Local M1–M4 and N5 follow-ups. Its independent verdict is pending. Please route the exact tip for review. The strict protected-host receipt and rendered record need their own independent acceptance before the author confirmation. [Prior independent review][review]

| Binding | SHA-256 |
| --- | --- |
| Published A§13 amendment | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` |
| D.3b freeze-input draft | `1cac95769a16545eeab34a92154c370081eb07c7b552f6fb1660e8c4ddc887a2` |
| D.3b package manifest | `5ec054d37d2934e015259dcf4808a9aa26dc4d15cf990d5d8ae79a311150dbd3` |
| Staged record draft | `a971520a7d73b0bc24bbf0e031460ad9a171c6ae46431a1ed3424707a81dd76e` |
| Static file manifest | `95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116` |
| Run II instructions | `9353db9460a69f0c093d699d16c13be59f29c8e31e3d0e33cbc6efcee5791abc` |
| Host wrapper | `3b9d715483e3cb320f9b7474738679fb1c3de35a53bf6ae4d5bc1424325f0175` |
| Supplementary checker | `de9b545178ebe2c132a3bee892448b76523da54e187b82b7c01bde620e8e4738` |
| Recovered A5 B manifest | `01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4` |

## Run II handoff

for: compute

Reconcile the existing `run2-stage-20261208a` staging session before starting any transfer. The Mac pane was `%30`, PID `58803` at observation. The protected-host journal and staging receipt determine its status. The A5 production session `a5-predict-20261208b` (PID `2329044`) and recovery `a5-predict-b-seal-20261208T1358Z-a2` (PID `2525884`) are complete in Compute report 104. Use those sealed bytes for Run II. [Compute recovery][compute]

After the coordinator publishes the reviewed package, use the [Run II commands][commands] from published `$C2` on deepthought. After II-P1–P7, stage the inputs and run the render block there, then run the check with the same variables.

```bash
ARMS_PYTHON="$ARMS_PYTHON" bash "$PACKAGE/check.sh" "$RECORD" "$ARTIFACT_ROOT" \
    /work/dwong/s2_release_20261123/release_sweep1_traindev \
    /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
    /ceph/dwong/paperb_t1_release_20261206/release \
    "$SWEEP2_FEATURES" "$G5_FEATURES" "$WORK" > "$WORK/strict-check.json"
sha256sum -- "$RECORD" "$WORK/postfreeze-check.json" "$WORK/strict-check.json" \
    "$WORK/p4-supplementary.json" "$WORK/p4-supplementary.sha256"
```

Return the Run II branch with the exact checker commit, record path and hashes, the status of both checks, the 15-file SHA-256 list and the run report. Keep private prediction vectors on the data host. The next steps are tier-E acceptance, author confirmation, D.3b freeze binding, the official same-job smoke and the separate author launch line. A4 drafting follows the staged freeze.

**Decided alone.** Used isolated Git metadata inside the assigned worktree because writes to the shared Git directory were denied. Preserved the parked edits. Checked the supplementary fields against the rendered record itself and reused the predict-only table and fold selectors. Used synthetic files for the desk run. Local submitted no host job.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/6ec8881d6457750b1b5950a06510f15eb917a40a/tasks/local/20261208-03-arms-frozen-assembly.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/dbc7dd15e91b52cc2952bee298c2fdd68fa0b141
[commands]: https://github.com/dowlingwong/Agent_paper_B/blob/dbc7dd15e91b52cc2952bee298c2fdd68fa0b141/docs/r1/proposals/arms_frozen_assembly_20261208/README.md#data-host-assembly-after-the-prerequisites-pass
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/201d6ab5cb930c67840d31d6196389405bf74d3d/docs/r1/reviews/A5B_RESULT_AND_STAGED_FREEZE_DRAFT_CLAUDE_REVIEW_20261208.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/50ee5ee924e2b12f794928d7e251c431a8d976b3/reports/20261208-104-a5-b-result.md
