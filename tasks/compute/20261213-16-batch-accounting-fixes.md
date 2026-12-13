# compute/20261213-16 — batch integration: accounting blockers I1, I3, N14 (Compute half; before any scheduler-run stage)

Tier-E `review-20261213-batch-adapter-claude` @ 4650d4dcc §8 (integrated c3afae7f4: CHANGES REQUIRED; 316 batch tests pass; end-to-end from
a second checkout passes only with consistent per-root caps). Fix with regression tests from the reviewer's run:
I1 monitor.py:859 — blocked_cap / blocked_disk must FREEZE the stage and alert (BATCH_EXECUTION §4), not log every tick (59 ticks, batch never
   closes). I3 GPU hours: wrapper.py:47 reads GPU-h from an env var defaulting to 0; charge.py:64 credits only the driver's direct child while
   trainers/servers are grandchildren → measure device time for the whole process tree / device UUID (nvidia-smi accounting or equivalent) and
   reconcile against the independent source. N14 monitor.py:573-603 — a present-but-unusable driver receipt must freeze, not become "no child
   started" with zero resources; cross-check driver-declared resources against process counters; the independent charge check must be a real
   reconciliation, not only a lower bound. Coordinate I2 with Local (local/20261213-17). Then: the reviewer's end-to-end with generator default
   caps and NON-ZERO charges, and one real tmux host run showing GPU-hour reconciliation (engineering, ≤ 1 GPU-h). Fresh worker review; report.
