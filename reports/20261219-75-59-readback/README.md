# compute/20261219-75 addendum 59 and -76 addendum 23 · CPU readback

Engineering only. Detached base 0b7d2908ed804d919e03e6e857da3dde6ba462d2. Delivery tip is the commit adding this directory. No resubmission, GPU, spend, attempt, guard amendment or protected read.

From this directory run

    python3 -B verify_cpu.py ../20261219-75-58/r5.json ../20261219-75-addendum-23-r4-pass/receipt/result.json | cmp - fixed.json
    (cd ../20261219-75-53 && python3 -B price.py | cmp - prices.json)

Both PASS. Recomputed all eight L and X decisions independently in standardized units. Matched both arm orders across three historical modes (96 decision comparisons). Confirmed eight fixture seeds, extra concurrent seed, 8/9/8 proposer input lengths and all three hashes per fixture row. Historical 50/50 complete exchanges, 25/25 strict parses and prompt edits. The production domain check remains separate. These checks cover neither K/P nor full production ledger equivalence. Preserve r5 profile ced8fe3bac65e9df410d8425ffc450064368ae2fa27e9e39c5e01fd46a1283e6.

## Ada 21:35 UTC

- pbc-20261219-75-ada59-render-2f3757e25d8345999925ad0db407a2d5 PID 1939128 exited 0. Pinned render.sh with errexit enforces archive and GGUF checks before both passes. Readback includes the log tail, binary and script hashes and resolved dependencies (CPU only). Both ID files hash to 89829ad1f7c665d91fe868324154014dd6477dfd0a95f7a9c1f04bab5d703705. Both byte digest lists compared equal. All eight prompts appear in the rendered bytes and all eight counts match. SHA256SUMS binds the exact CPU inputs and IDs. Live equality still requires server checks.
- pbc-20261219-75-ada59-scope-d646dfe953b34d8e9acb2a13a79464f4 PID 1939860 exited 0. Stored digest matches the previous scope.log after dropping its two transport lines. Scaled components only.
- D.3c pbc-20261219-76-ada19-runtime PID 1638 and receiver 1194027 preserved. Receiver write_bytes 8365662208. Manifest 24969 rows, 7929572101 bytes, snapshot fad79b20d48c6ff8a9ce1286dbaebef6192bdc0c2659166ce1a73bbe4cf46b63. Await final readback without resend. Next poll at or after 21:40:16 UTC.

Science r5 REJECT. Next is -75 addendum 61 CPU design only. Release /Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-v-20261215T183057Z clean at delivery commit after push, no dependencies. Reviewers verify release, full detached SHA and worktree_budget.py --check-reuse. Inherited compute-20261209-round155 b787b04b9bc52df53fcedafec55c928a1e639bcf still needs index and tree reconciliation.
