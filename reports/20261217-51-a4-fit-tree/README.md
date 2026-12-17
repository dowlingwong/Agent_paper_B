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
