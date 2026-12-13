# Independent worker review of local/20261213-17

## Round 1

Base `c3afae7f45c77f5c5f50a72875a16fc4972c6c83`, candidate `a8e57605ef182fe40aaebf952c1ba666cdefdec0`. Scope is Local I2 from Tier E `4650d4dcc` §8. The 323 tests in `r1/tests/test_batch*.py` passed in the gate-prep environment. CPU, explicit device hours, GPU placement, CNY and token reservations are now projected from Local budgets. The ordinary nonzero-charge case closes.

**CHANGES REQUIRED.** Independent synthetic probes still reproduce a blocked stage with default caps. These use the integration fixture's `local_data`, a matching stage accounting formula and cap, recomputed digest, `build`, and alternating `run_once` and `complete_all`.

1. Five roots in batches of two, each reserving 10 device seconds, stage limit 50 seconds. Submissions were 2, 2, 0. Four verified and one blocked. The sum of five projected reservations is 0.01388888888888889 hours. The converted stage cap is 0.013888888888888888 hours. Strict comparison in the extra cap check stalls the last root.
2. Two serial roots reserving 10 device seconds each, stage limit 11 seconds. The first spends 1 second. Local admission correctly allows 1 + 10, but the monitor retains the original reservation and compares 20 against 11. One verified and one blocked. The same issue occurs with 10 tokens per root, a 10-token limit and zero spent by the first root.

Keep the Local policy's actual-plus-outstanding check intact. Reconcile the semantics of the extra cumulative reservation check with that policy and test both cases. This review grants no scheduler or campaign authority. The full-suite comparison and real subprocess fixture belong to the owning worker. Compute I1, I3 and N14 remain separate.

## Round 2

**ACCEPTED for Local I2** at `c1627ddfb886618436354443f5e1204707f6874b`. All 327 batch tests passed in the same environment. The generator now mirrors the monitor's ordered addition for cumulative device and token reservations. Mandatory Local admission independently enforces the actual-plus-outstanding limits in native units. Both checks use the same Local source for each reservation.

I repeated the independent probes. The five-root stage submitted 2, 2 and 1 roots and verified all five. Both two-root stages verified both units. A negative control with 10 device seconds at stage level and one second already spent froze before the next 10-second reservation. This closes both findings for default projection. Explicit Compute device/token caps still constrain cumulative reservations. The acceptance covers engineering code only. Separate Compute accounting work, matched full-suite comparison, subprocess evidence and coordinator review remain outside this verdict.
