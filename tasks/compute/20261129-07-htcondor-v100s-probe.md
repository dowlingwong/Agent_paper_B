# compute/20261129-07 — HTCondor: one matchmaking probe for the GridKa V100S slots (information only)

Coordinator read (29 Nov 02:05) from deepthought: ETP TITAN X (2 free), deepthought2 L40S (1 free), NEMO2 L40S ×2 and H200 ×2 free — all `Start = false`;
GridKa A100 `c03-001-175` 8 free but `Start = false`; A100 on 167/179 busy; **GridKa V100S on `c03-001-159`: 7 GPUs free, `Start` undefined** in the
collector view (it may depend on the job). Submit one tiny CPU+1 GPU engineering probe (`nvidia-smi`, `hostname`, container check, 2 minutes) requesting
the V100S, to learn whether our jobs match and run there. No Paper B workload. Record match/no-match, the slot and the reason; remove the job after.
Priority: low (with the 3-hourly pool read).
