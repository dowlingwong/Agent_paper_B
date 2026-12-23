# HTCondor lane for the R1 stages, 24 December 2026

**State:** code and tests only. No job has been submitted with it.

- **Programs:** [htc_lane.py](../../../../r1/batch/htc_lane.py) prepares, submits, watches and collects the roots of one stage from the schedd on `deepthought`. [htc_job.py](../../../../r1/batch/htc_job.py) runs inside the job.
- **Assignment:** R1-BC-QUALITY-EXPANSION-DEC23, points 3a to 3d of the order (`step-a251f88f6d9a-6`, Compute).
- **Rules it enforces:** one claim and one worst-case reservation per root, `request_disk` at most 35,000,000 KB, one hash-pinned input archive unpacked in the job's own scratch, `condor_q -better-analyze` for a job that has not matched after 10 minutes, no second submission of a root.
- **Independent check:** the second round found two defects. Another pool's idle jobs were analysed as well, and two concurrent `prepare` runs could both write. Both are repaired. A job that leaves the queue without a history record is now reported after one hour.
- **Tests:** 21 of 21 pass with Python 3.9.6 and 3.11.5. The version before the repair fails exactly the three tests that were added for it.
- **Before a first submission:** an ACCEPT of the stage by Science, its row in PLAN section 10, and one real job of the smallest size through this path.
