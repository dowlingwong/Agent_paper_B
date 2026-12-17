# §4A audit: a fit is its whole process tree

Found by the attack of local -50 on fd9471318. Corrected in 8499823ee, candidate merge e65f9afee. Linux host deepthought, 17 Dec; three children call `setsid` and burn CPU, each writes its own clock; reservation 1.0 CPU-s.

| Case | Independent CPU-s, former code | Now | Left alive now |
|---|---:|---:|---:|
| fit waits | 3.00 (each child ended by the inherited limit of 1 s per process; the fit itself never ended) | 0.79, limit | 0 |
| fit waits, children also lost their parent | not run (former code was ended by hand after the first case) | 0.78, limit | 0 |
| fit ends at once | not run; local -50: 1.39, not charged, alive after the fit | 0.17, charged 0.18 | 0 |
| fit ends, parent lost | not run | 0.15, charged 0.19 | 0 |
| monitor late by 0.3 s, four cases | not run | 0.33 to 0.49 | 0 |

60 fits beside six loops of short processes that are not children of the runner: no false stop. Another child of the runner that existed before the fit is left alone.

A first run of the new tests hung, because its loops of short processes were children of the test process: their orphans came to the subreaper and were taken for parts of the fit. The runner of the audit has no other children. The test now starts them apart.

## Is the one-CPU restriction real?

Measured on deepthought through the audit's own path (`_run_fit_in_group` with the real `run_config` and worker), start configurations, engineering seeds 901 and 902, every thread below the runner sampled every 20 ms from outside (`one_cpu_check.py`). The runner may use CPUs 24 to 31. Fit process and the training process below it: CPU 24 only, every thread. The only other processes below the runner with the full set are three, one per fit: the guards. CPU over wall time: 1.18 of 2.12 s and 1.04 of 1.86 s. So the CPU time of a fit stays below its wall time, and a limit on the wall time of the audit also limits its CPU time. At about 2 s per fit, 1,680 fits need about one hour of the 4.3 allowed.

The third case (`openml_breast_w`) was refused before training, because the check passed a file that is not editable there; it shows nothing. The worker's log printed the metrics of the two engineering seeds; they belong to no roster and are not used. The cutoff itself is shown by Compute (-48, addendum 7 A).
