## 7. Original `per_call` implementation and review history

The author selected `per_call`. The §3.1 harness descends from the implementation below. Its original branch was
`local-20261212-d3c-per-call-verify-seeds` @
`100dd560a3819853aebe2d366eca581e0bd3014a`, descending from
`0af0a49c4bee598231ab6f2193d3e25a93838a9b`:

1. An optional provider receives `(instance_seed, proposer_call_index)` and
   returns the two seeds. With no provider, the static `verify_seeds` path is
   byte-identical at one output path with a deterministic clock.
2. Every pair uses the existing strict two-seed contract. Malformed pairs and
   any seed reused from an earlier verify call are refused. The accepted
   verify-block schema is unchanged; the enclosing ledger step is the
   proposer-call index and the block records the pair.
3. W = 20, the 80-call cap, four-worker verify charges, A0 behavior,
   snapshot/accounting logic and `noise_floor`'s import closure are unchanged.
4. Focused tests cover calls 1, 2, 79 and 80, invalid proposals, malformed and
   reused pairs, provider failure, unfundable verify and static-path identity:
   **112 passed**. The matched full harness suite has the same 45 FAILED/ERROR
   IDs at base and tip, with **0 new**; the pre-existing elapsed-time helper is
   watchdog-terminated in both lanes.
5. C5 candidate `local-20261212-d3c-per-call-runner` @
   `53f38821fbb979b679e72de750d8e7b655ad605b` passes the provider derived from
   `d3c_namespaces.verify_seed`. A synthetic production-roster C5 -> real harness
   -> C7 test passes, including exact seed law, schema, four verify charges and
   six total worker runs. No outcome or analysis semantics change.

The independent tier-E review is
`docs/r1/reviews/D3C_PER_CALL_VERIFY_SEED_INDEPENDENT_REVIEW_20261212.md` at
review tip `377c27b11b2d41d0ccef4b37d49a06100da79b96`, SHA-256
`4b155c9f4286331698d577ae1dfd71f2cb62cdf87ea99efe3c9b1a2aadf8d95a`:
**FINAL VERDICT: ACCEPTED**, with no blocking, major or minor findings. The
Paper B matched suite has the same 89 FAILED/ERROR IDs at base and tip, with zero
new failures. `fixed_pair` remains supported but is not selected;
`separate_shared_setup` remains refused and is outside this stage.

## 8. Production requirements

### 8.1 Worker environment, placement and cost

Use `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python` for the two image tasks
and `/home/dowling/r1_tracks/t1_tasl/envs/jax312/bin/python` for Breakout.
The preflights used Python 3.12.16 and NumPy 2.5.4 with torch 2.6.0+cu124
or JAX 0.4.35. Re-stage each node from the pinned harness and verify the
runtime, manifest list and data hashes before admission. Record the exact
environment in the launch binding.

| Node | Environment | Observed peak (MiB) | Manifest-list SHA-256 | Data-manifest SHA-256 |
|---|---|---:|---|---|
| `mlab_cifar10` | `torch312` | 1,110 | `1693274e5c77288a4c62c0a3d1338ca2bf3db32a50aba8ab2aaae81d01754e46` | `43fdf860d14167926815428e09cb507f491cc7504fec8fd228bc2d8974f408a3` |
| `mlgym_fmnist` | `torch312` | 990 | `a53c0d8e4a1ec4e814a0b3d71dccc5d04ebcfab32262887d2de1718cd72a02bd` | `24cb34483c5a23b4e7a198ac2840044171f2668d4f8cb3fe8b5e53ac69cadc32` |
| `mlgym_breakout_minatar` | `jax312` | 952 | `36cd924f98e66b3c82664ee1b540551d766fea36044b184fce122102d667094e` | None (gymnax simulator) |

CIFAR-10 passed three seeds after an import-order failure on the first
attempt. Preserve both records. Breakout passed three seeds. Fashion-MNIST
has the eight-campaign smoke and the separate worker peak measurement.
These checks establish feasibility only.

Reserve **at least 1,110 MiB** for the worker on every task and keep
2,048 MiB of headroom. The smoke worker reserve fell 86 MiB short on
CIFAR-10. A5 also needs a 9,360 MiB sidecar reserve. The measured
increment was 9,346 MiB (9,748 total less 402 idle), only 14 MiB below
that reserve. Apply these minimum free-memory checks before placement.

| Arm | Worker + headroom + resident service (MiB) | Minimum free (MiB) |
|---|---:|---:|
| A0, A2, A3 | 1,110 + 2,048 + 0 | 3,158 |
| A5 | 1,110 + 2,048 + 9,360 | 12,518 |

Raise the required total by any increase in the worker reserve. Recheck
actual memory after loading A5, verify the reserve and remaining worker
capacity, and enforce zero forecast/training overlap. Require §8.2 for
every arm. These thresholds do not guarantee that each edit will fit.

**Cost including terminal audits.** The published 77.68 GPU-h central
estimate covers search and its staging allowance. It omits C6. At 48
campaigns per task, C6 adds 1,440 runs if all final programs equal their
starts and 2,880 if all differ. No campaign borrows another’s audit.
Using the §4.1 `projection.json` full-run estimates in seconds, the larger
case adds `48 × 20 × (6.9155 + 13.2841 + 43.2958) / 3600 = 16.9321`
worker GPU-h. The smaller case adds half. Neither is an audit measurement.

Compute’s `audit_inclusive_projection.json` gives the following totals.
Each range runs from all finals unchanged to all finals distinct from
their starts. The task mix for audits stays fixed in every row.

| Search scenario (GPU-h) | Before audits | Worker only during audits | Both leases during audits |
|---|---:|---:|---:|
| Lower, one staging period | 61.89 | 70.36–78.82 | 78.82–95.75 |
| Central | 77.68 | 86.15–94.61 | 94.61–111.54 |
| Full calls at Breakout speed | 133.74 | 142.21–150.67 | **150.67–167.60** |

Plan for **111.54 GPU-h** in the central case until a reviewed schedule
shows the idle proposer can be released during serial audits. The stress
case crosses 150 GPU-h with both leases even if every final equals its
start. With only the worker held, the all-distinct case also crosses.
These estimates omit extra losses, restarts and queue waits. Before
signature, review the projection and lease schedule and report
`max(150, reviewed central projection)` to the author. The current line
is **150 GPU-h**. At the first crossing, notify the author immediately
and continue unless a separate STOP applies.
Count each physical card’s held time once, including staging, idle periods,
failed attempts and retries. Separate deployment, verification, sidecar
and audit costs. The smoke used 13.56 GPU-h across all attempts including
staging. Keep those engineering charges separate from production.

### 8.2 Card sharing and monitor failures

Apply R1-D3C-FOREIGN-SHARE. Require zero foreign processes at admission
and each campaign end. Wait for a busy card before admission. An end
check that fails cannot admit the campaign. Monitor every worker run
and every physical C6 audit run, including the ten start audits when
the final tree is unchanged. Record start, intermediate and end samples
with index, time, count and memory in `co_tenancy`. Omit foreign PIDs.

A mid-run sighting alone allows work to continue. Mark that run and its
campaign `card_to_itself = false`. Carry the flag through the last audit,
even after the other process leaves. Reset it only at a new campaign
attempt. A sighting confined to an audit still excludes the campaign
from the paired sensitivity rows that use it. It stays in the full
analysis if it completes.

Before classifying a resource failure or reporting exclusive use, match
the monitor IDs and counts to the worker intervals and charged ledger
(baseline, proposals, retries and verification). Reconcile audits
separately against the C6 execution record, counting reused results
only once. Recompute foreign presence from raw samples and check the
run and cumulative flags. On missing or contradictory records, withhold
classification and stop for reconciliation. Never default to exclusive.

A proposal or audit that times out or runs out of memory (OOM) on a shared
card counts as an infrastructure loss under §8.4. This holds even
if the foreign process left after an earlier sighting in the campaign.
For an audit, record the loss before applying §9.4 and recover the
campaign with all its audits. Exclude the lost attempt
from the results. Only an exclusive campaign can incur a proposal
failure from the G.1b time budget. Preserve baseline and exclusive audit
STOP rules. A kill, reset or lost connection also follows §8.4 when
confirmed as infrastructure loss.

R1-D3C-MONITOR-RETRY still bounds sampling. On an OS error, nonzero exit,
signal, five-second probe timeout or unparsable result, retry the failed
sample at most three times with 0.5, 1 and 2 seconds of backoff. Log every
error and retry with foreign PIDs removed. The initial probe and three
retries bound the nominal gap at about 23.5 seconds. Three failed retries
STOP. A successful sample follows the sharing rule above, which supersedes
the earlier immediate STOP on any sighting. This retry applies only to
monitoring and never repeats a scientific observation.

### 8.3 Proposer release

Use the [sidecar launcher](../reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py)
at the header hash. Rehash `d3c_health_adapter.py` against the bound
[proposer record](https://github.com/dowlingwong/Agent_paper_B/blob/b0fa4853165adc47807f0bad8e759fea5366419f/reports/20261215-10-launch08-final/evidence/proposer/run-record.txt).

**Component history.** The [watchdog at `8f137627`](https://github.com/dowlingwong/Agent_paper_B/commit/8f137627efdddde2d6cda92ee493057310930830)
passed nine focused tests in job `d3c-watchdog-fix-suites-20261215c`.
The [component review](https://github.com/dowlingwong/Agent_paper_B/blob/e20b583f4bb0ea105bc5c29f1eed9286e9e06d57/REVIEW.md)
accepted it with minors. The component suite recorded zero new failure
or error IDs against `97417f5e`. Only the `component_watchdog_*` fields
refer to those receipts. The older job on `65e4f7b3` failed and stays closed.

**Before dispatch.** Use the three tools and tests in §3.4. The watchdog
still matches the component. The sender and wrapper have changed.
Compute must establish that the worker reaches the watchdog that owns
release of this particular proposer. A path can have the same spelling
on both hosts and refer to different files.

1. **Bind both ends.** On TASL-2 verify the worker files, the local
   copies of the three scripts and the wrapper and sender URLs. Pin the
   routable client address and the TASL-7 listener address separately.
   The explicit client port must equal the listener’s `--port`. Check
   the complete argument lists below against their declared types and
   values. Supply one `argv_argument_kinds` entry per argument, including
   flags and the separator. Use absolute paths. Verify immutable files
   by digest, directories by purpose and a fresh output root by its
   absence and existing parent. Verify the note, binding, specification
   and runtime against separate digests. Keep private token files out
   of digest maps. Record paths only.
2. **Verify the remote paths on TASL-7.** At staging, Compute writes
   `d3c_watchdog_attestation/v1` on TASL-7. Bind `watchdog_attestation_path`
   and `watchdog_attestation_sha256` through the reviewed runtime.
   Record `host`, `observed_utc`, watchdog `pid`, `process_identity` from
   Linux process start time, actual `argv` from `/proc/<pid>/cmdline`,
   `watchdog_sha256`, `proposer_dir`, `lease_path` and `token_file_path`.
   Match the last three fields to the watchdog arguments, and the host
   and lease to the proposer attestation. Include a separate hash-bound
   staging record of the directory listing, executable hashes and
   observed lock holder. Connect the directory’s process IDs to the
   attested adapter and server. Check the private path and permissions
   on its own host. Require new records for any restart.
3. **Check the live listener.** Before the first heartbeat and before
   each dispatch, require `GET /health` to return `status=ok`,
   `released=false` and the attested watchdog PID, proposer directory
   and lease path. Confirm the watchdog starts unarmed. Check the first
   authenticated heartbeat advances the counter and arms it. Require
   a fresh, armed heartbeat at dispatch, no decrease in count, and
   evidence of progress between successive root checks. Validate the
   proposer separately under §8.5. A changed identity stops the driver.
   An unavailable check holds dispatch until ownership is established.

**Gaps at this candidate.** The [wrapper](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/tools/d3c_production_wrapper.py#L418-L444)
starts the sender without waiting for the [driver’s check](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L1300-L1313).
The driver accepts an already armed listener on its first check. It
requires a count increase across its own first beat, then checks for
freshness and a nondecreasing count. Demonstrate the order from the
first process start and verify counter progress at each root. The
[attestation check](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L1486-L1525)
compares fields and hashes. Compute must verify the live lock holder,
the directory contents and the source of the process identity separately.

**Heartbeat failure.** On the first failed heartbeat, alert and record
the failure. Let work already in flight finish. Hold new campaigns,
worker runs (including verification), C6 audits and manager calls.
Use one shared check immediately before each launch, after any
blocking setup. The wrapper writes a sibling
`<fresh-root>.heartbeat-freeze.json` marker. Record the freeze and
resume events. On `HEARTBEAT_OK`, clear the marker and recheck health
and identity before resuming. If the marker cannot be written or read
reliably, stop dispatch and escalate. With a working marker, one failed
beat alone keeps the driver alive. Stop on sender exit (including
after three consecutive failures), an identity change or a marker
failure. Independent failures and signed STOPs still apply. The
watchdog can release the proposer after 20 seconds of silence. If an
in-flight call then fails, reconcile a possible `manager_transport_loss`
under §8.4. Never infer an outcome from elapsed time.

**Dispatch check.** The [shared check](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L361-L387)
waits for the freeze marker to clear, queries the watchdog and
checks the marker again. If a freeze starts during that query,
the driver waits and requests fresh health and identity information
before continuing. Both [worker and verification runs](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L3994-L4013)
and [individual audit seeds](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L4384-L4396)
pass this check after monitor setup. Each [manager call](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L3913-L3928)
passes it after prompt construction and before transport.

In simulated failures, the [earlier manager callback](https://github.com/dowlingwong/Agent_paper_B/blob/c6895c339c9f76d48674aeafac1a3e0bd1e01e88/reports/20261215-01-r7-manager.md)
started a second request during the freeze in nine of nine injected
cases. At `a280d6dc2`, the same nine cases produced zero such
starts. No request reached a live model. Repeat the checks in §8.5
with the gate supplied when constructing the campaign factory.
Verify that each held operation starts once after a successful
health check. Keep these timing tests separate from campaign results.

**Marker failures.** The [wrapper](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/tools/d3c_production_wrapper.py#L176-L249)
tries a direct write if replacement fails. If both writes fail or
the marker cannot be cleared, the [supervisor](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/tools/d3c_production_wrapper.py#L352-L387)
requests driver termination. Treat an unreadable or malformed marker,
including any symbolic link even if its target is absent, as a hard
STOP. A valid marker uses `d3c_heartbeat_freeze/v1` and a positive
integer `wrapper_pid`. The driver waits 50 ms between checks while
frozen. If the owner disappears during a valid freeze, it records
`confirmed_kill_or_reset`. A malformed marker alone cannot establish
that loss. Verify the cause before considering recovery.

**Argument checks.** Retain the [R13 checks](https://github.com/dowlingwong/Agent_paper_B/blob/ab7d3c677e59858cd915d87aaf8c4561bfa01f8e/docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R13_20261215.md#L189-L228).
Reject missing, repeated, swapped and extra arguments. Match the live
arguments to their templates, including each PID, process identity
and digest. Test private path exclusion using fabricated files only.
Use Linux `proc:` identities on both hosts and test both process markers.

**Release timing.** The threaded service uses a five-second handler
timeout. The nominal release budget after the last heartbeat is
20 s silence + 0.25 s polling + 15 s graceful shutdown + 5 s forced
shutdown + 10 s lease wait = 50.25 s before recording. An in-flight
heartbeat can add time. Measure loss to recorded release in Gate A.
Never reuse the smoke watchdog, runtime, attestation or lease.

1. On TASL-7 start with `9>&-` and close inherited descriptors above
   stderr. Bind the watchdog only to the Tailscale interface. Keep the
   token private (mode `0600`). Verify staged health with `released=false`
   and `armed=false`. At driver start require a successful authenticated
   `POST /heartbeat` and verify `armed=true` before dispatch.
2. Review the proposed argument vectors below. Angle brackets identify values that
   Compute must resolve and bind in the reviewed launch materials.
   Supply the script interpreter and paths by absolute path. Match the
   wrapper’s interpreter for the sender. Bind the token file path only.
   Record the two PIDs and their process identities at creation and
   check both identities on every beat. A surviving sender must cease
   when either process dies. A stalled request must never delay expiry
   past the end-to-end release bound.

   ```text
   <python> <wrapper> --driver-python <driver-python> --driver-script <driver>
     --watchdog-url <url> --token-file <path> --heartbeat-sender <sender>
     --token-env D3C_WATCHDOG_TOKEN --heartbeat-interval 5.0 --heartbeat-timeout 5.0
     --max-failures 3 --freeze-grace-s 5.0 --
     --note <note> --note-sha256 <digest> --binding <binding> --binding-sha256 <digest>
     --launch <spec> --runtime <runtime> --out-root <fresh-root>

   <python> <sender> --url <url> --token-file <path>
     --wrapper-pid <wrapper-pid> --driver-pid <driver-pid>
     --wrapper-identity <wrapper-identity> --driver-identity <driver-identity>
     --interval 5.0 --timeout 5.0 --max-failures 3

   <watchdog-python> <watchdog> --proposer-dir <proposer-dir> --lease <lease>
     --bind <interface-address> --port <port> --token-file <watchdog-token-path>
     --adapter-marker d3c_health_adapter.py --server-marker llama-server
     --heartbeat-timeout-s 20
   ```

   Each paragraph is one argument vector with visual line breaks.
   Verify the driver can import the bound checkout in script mode.
   The runtime checks agreement between declared argument lists.
   They cannot by themselves establish which processes actually ran.
3. Preserve the driver exit code. On exit or catchable termination
   (`EXIT`, `INT`, `TERM`, `HUP`) request authenticated `POST /release`.
   Follow the heartbeat rule above. If the watchdog dies,
   freeze dispatch, log and alert. Check ownership via G8-2 and use
   the owned manual release path if needed. A network partition can trigger release during a live run.
   Reconcile the job and lease before classifying a confirmed lost
   connection under §8.4. Uncertain ownership is a STOP.
4. Gate A must send SIGKILL to the test wrapper alone and
   observe `trigger = "heartbeat_timeout"`. Also test driver loss, a
   stalled client and failed release. Require release within **60 s**
   of loss, including detection, shutdown, lease check and recording.
   Verify the successful release record, absence of the owned processes
   and free lock independently even on exit zero. A missing or FAILED
   record blocks dispatch and requires escalation.
5. Rehash all three tools and their tests in the integrated tree.
   Bind the wrapper and exact argv, including first-failure monitoring
   independent of the sender’s three-failure exit. Recheck the integrated
   tree under §9. A source change needs new hashes, tests and review.

### 8.4 Attempt integrity and retries

**One unit is one campaign and its C6 audits.** R1-D3C-PRODUCTION-AUTHOR-RULINGS,
R1-CARD-SHARE (3) and R1-NO-TIMEOUT (1) govern recovery. Schedule all
four arms and their audits together for each task and start. Identify
each campaign by stage digest, task, instance seed and arm. A campaign
is complete only when its required audits and checks have passed and
its completion is sealed. A loss during an audit interrupts that unit
even when search has finished.

- Pause dispatch. Seal the incomplete attempt, including the point of
  interruption, logs, receipts, sample counts, memory and costs. Preserve
  it for reconciliation only. Verify an allowlisted infrastructure cause,
  terminal job state, unique ownership, charges, reservations, leases,
  unchanged inputs and a fresh path under the signed conditions. Hold
  any ambiguity for review. Never choose by performance.
- Verify each prior completion and its audits against their sealed hashes
  and the manifest. Import them as immutable inputs with their original
  flags and charges. Never reopen them, even under another ID spelling.
  Stop on a tampered record, duplicate key or unexplained gap.
- Under the reviewed operator procedure, rerun only the interrupted unit
  from its initial state in a new attempt directory. Keep the same command,
  assignment, seeds, pins, hardware class and caps (§6). Run its audits
  afresh. Never resume a partial ledger, repeat just one operation or
  reuse a partial audit. Continue with untouched units in roster order.
  Reconcile charges across attempts once per physical execution. Require
  exactly one verified completion for each of the 144 campaign keys
  before sealing the analysis input.
- A valid scientific failure, invalid proposal, failed or nonfinite
  audit under §9.4 or signed STOP is ineligible. Classify a shared-card
  audit timeout or OOM under §8.2 before applying that audit rule.
- Separate operator recovery from automatic batch retries. R1-CARD-SHARE
  places no numerical limit on confirmed infrastructure losses. They
  produce no scientific outcome. Automatic retry is disabled for this
  stage. Any future authorization enabling automation must retain
  BATCH_EXECUTION §4, including
  the one-retry ceiling and the stop before retrying the second consecutive
  distinct failed root in manifest order across batches. A second loss
  on the same unit stops automation. Escalate for reconciliation before
  any further action. Neither the batch guard nor a failed monitor sample
  grants a new scientific attempt.
- A refusal, operator error, unknown job state, conflicting receipt or
  unreconciled cost blocks recovery. Preserve all prior STOP records and
  commits in a hash-linked history. Never resume into an old directory.
  Before signature, reconcile the manifest and reviewed driver on
  the recovery unit and the W ledger.

**Which losses can qualify?** The [driver allowlist](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L208-L239)
limits the causes an operator may consider. A recorded type still
requires independent confirmation and all the checks above.
For watchdog or monitor losses, retain `loss_source=structured`,
`loss_type` and `structured_loss_evidence` from the sealed STOP,
including when a runner wraps the original exception.

| Recorded type | What to verify |
|---|---|
| `confirmed_lost_connection` | Watchdog transport failed or the matching watchdog reported `released=true`. Retain the endpoint and error type or the release event. Verify ownership and release. |
| `monitor_lost` | A co-tenancy sample failed after all three retries in §8.2. Preserve the errors and retry count for worker or audit runs. Other monitor warnings alone remain hard STOPs. |
| `confirmed_kill_or_reset` | Check the signal or loss of the wrapper during a freeze against host records. |
| `shared_card_resource_loss`, `card_share_timeout_or_oom` | Verify the resource loss and sharing history under §8.2, including audits. |
| `lost_verification_run`, `manager_transport_loss` | Confirm a lost verification run or manager connection. Preserve every charge. |
| `host_or_kill` | Reserved for the operator reconciliation record in §8.5 when no terminal record exists. |

The [health check](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L3222-L3277)
checks PID, proposer directory and lease path before interpreting
`released`. Any mismatch, invalid response body or invalid heartbeat
is a hard STOP. The client also catches HTTP status exceptions as
transport failures. A 403 on a heartbeat can therefore carry
`confirmed_lost_connection`. Inspect the cause. Refusal, authentication
or configuration error bars recovery even with that label.

**When a sealed STOP has no loss type.** Only the coordinator may
classify a previously unclassified infrastructure interruption after
reviewing independent evidence. Leave the original `STOP.json` and
seal intact. Bind one separate [record](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L2366-L2427)
with exactly these fields.

- Set `schema` to `r1_d3c_loss_reclassification/v1`. Match the positive
  integer `attempt`, original file digest `stop_sha256` and the launch
  binding’s `note_sha256`. Require the canonical roster `campaign_id`
  matching the failed unit. Use JSON null only when no unit was active
  and the sealed record has no failed unit. Verify the completed prefix
  and next pending campaign independently in that case.
- Give `reclassified_loss_type` as one string from the table excluding
  `host_or_kill`. Require `signed_by`, `signed_utc`, `reason` and
  `evidence`. Verify the signer against the coordinator decision.
  The driver checks for a nonempty name. A name alone proves no authority.
- In the bound prior-attempts receipt, add the absolute `path` and
  `sha256` under `loss_reclassifications`. Reject duplicates, unmatched
  records, changed bytes, a classified STOP or a reconciliation record.
  Retain `original_loss_type` and `loss_reclassification_sha256` in
  the history. Check `recovery.loss_reclassification_record_sha256`
  for a reclassified last attempt.
  This step cannot override a hard STOP, permit an automatic retry or
  replace the separate second-loss escalation in §8.5.

### 8.5 Production driver and engineering rehearsal

The smoke driver cannot serve as the production driver. Require the
reviewed production commit and tree, driver digest, runtime schema,
wrapper, full dependency list and synthetic receipts before signing.
The header digest of `production_driver_delta.json` binds the proposed
PD-1 through PD-10 requirements. It cannot fill `production_driver_commit`.
After signature and before production, demonstrate the following
conditions in Gate A under separate engineering authority.

| Check | Acceptance condition |
|---|---|
| Roster and decisions | Remove smoke-only node and seed assumptions from constants, controller, fallback, GPU checks, node spec, paths and validation. Exercise all three tasks × four arms with stubs, through C6 including reuse, failure and disjoint run IDs. Check §4.2 request bytes, §6 scales, 20/80 caps, C4 boundary calls and per-call verification. |
| Runtime | Walk every bound path, argv and hash including nested runtime references. Verify the launch-08 driver interpreter `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` and its LightGBM import separately from §8.1 worker interpreters. Verify both hosts and the routable adapter endpoint before Gate A. |
| Isolation and data | Use sibling delegated scopes and a live fork/join probe. Exercise a non-evidence worker on each task inside the 8 GiB worker scope. Verify both image manifests, Route 1 snapshots, Breakout with no data directory and `XLA_PYTHON_CLIENT_PREALLOCATE=false`. |
| Memory | Exercise the longest admissible history prompt at call 80, including the actual bounded C4 input. The call-21 fixture left only 14 MiB. Verify peak within reserve, both §8.1 admission thresholds, sidecar absence outside A5 and zero forecast/training overlap. |
| Attestation | Require an observation at or after signature and at most 24 h old at launch. At each root verify health, identity, GPU, ownership, lease, model and a record no older than 24 h. Under PD-2, link each renewal to the prior digest within 12 h of the previous observation for the same live process. Test both 12 h and 24 h boundaries. Reject a gap, changed identity or stale record. Restart requires a new binding. |
| Transport | Remove the smoke driver’s explicit 600 s LLM read timeout and override the harness default. Verify no LLM or sidecar inference read deadline throughout the client and adapter path. Test a reply delayed beyond 600 s with a simulated clock. Bound connection establishment and health probes. An operator may classify documented loss of progress under §8.4. |
| Dispatch | Exercise §8.3 at campaign entry and before every worker, verification, audit and manager launch. Record start times, freeze and resume events, health checks and call counts. Verify that an in-flight call finishes without replay and the next call waits. |
| Recovery | Exercise §8.2–8.4 with fabricated losses, failed probes, ambiguous acknowledgements, exhausted W, repeated roots, and recovery across a batch boundary. Require unique intents, no repeated admitted work and complete charge reconciliation. |

**Records for interrupted work.** Apply §8.4 to every case. These records
describe what happened. They never authorize an automatic retry.

1. **Catchable signal.** During execution, SIGTERM, SIGINT or SIGHUP
   raises a structured loss. Seal `STOP.json` with `loss_source=signal`,
   `loss_type=confirmed_kill_or_reset` and the signal number in
   `structured_loss_evidence`. Retain the failed unit, verified prefix,
   progress count and chain head, monitoring and cleanup records.
   Confirm the actual cause independently. A signal alone cannot
   turn operator error or an evidence STOP into an eligible loss.
2. **No terminal record after a kill or reset.** First confirm job
   termination and ownership from the journal, host and lease records.
   Resolve costs and reservations. With reviewed operator authority,
   use the [reconciliation mode](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L2481-L2753)
   of the bound driver on the original unsealed attempt. Supply
   `--reconcile-root`, `--note`, `--note-sha256`, `--binding`,
   `--binding-sha256`, `--launch`, `--launch-sha256`, `--operator`
   and `--evidence`. Match the launch ID and exact root against the
   signed binding. Verify paper ancestry. For a harness supersession,
   pass the verified harness checkout to [`--harness-root`](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L5432-L5448)
   so that the driver [checks ancestry](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L2514-L2536)
   as well as both endpoints. Test an ancestor and a non-ancestor in
   that repository. Inspect the root read-only first.
   Verify the ordered `progress/` chain and every completed campaign
   and audit seal, including imported records. Refuse an existing seal
   or terminal record, a gap, tampering or an unjournaled completed pair.
   If a terminal file or seal is partial, preserve it and escalate
   before any write. The [seal writer](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_tree.py#L248-L254)
   refuses symbolic links but can overwrite a regular `SHA256SUMS`.
   Confirm the seal is absent before invoking reconciliation.
   Write `RECONCILIATION.json` once (`r1_d3c_operator_reconciliation/v1`),
   then seal the root. Record `host_or_kill`, operator, signing time,
   attempt identity, pins, completion provenance, next pending campaign
   and evidence including root, progress count, chain head and operator
   evidence. Match that campaign to the interruption independently.
   Preserve the record and seal digests in the reviewed recovery
   materials. Bind the prior root seal through the prior-attempts
   receipt. An ambiguous boundary stays on hold.
3. **Second or later loss on one campaign.** Count all prior losses
   for its canonical ID. Hold recovery until the coordinator signs
   exactly one matching `r1_d3c_recovery_escalation/v1` record for
   one further attempt. Require `campaign_id`, `prior_losses`,
   `authorized_attempt`, `note_sha256`, `signed_by`, `signed_utc`,
   `reason` and `evidence` alongside `schema`. Bind the absolute path
   and SHA-256 in `recovery_escalations` in the prior-attempts receipt
   covered by the launch binding. Verify the signer against the
   coordinator decision separately. A nonempty name alone cannot
   establish authority. Reject an absent, duplicate, stale or mismatched
   authorization. Retain the record digest and approved attempt in
   recovery history. Another loss needs another reconciliation.

**Gate A checks after signature and before production.** Use separately authorized engineering
fixtures. Keep synthetic outcomes out of the evidence table.

1. **Recovery and accounting.** Interrupt campaign k separately during
   search and during C6. Exercise all three signals, an uncatchable kill
   and a host reset. Test the first campaign and the interval between
   campaigns. Require byte-identical completions 1 through k−1, one
   fresh k with its audits and one execution of each remaining unit.
   Reconcile all 144 unique completions and every physical charge.
   Verify the imported worker ledger at each admission. Test missing
   and altered progress, duplicate imports, and two losses with and
   without the exact escalation record. Keep automatic retries disabled.
2. **Sharing and STOPs.** Require `audit_monitoring=true` on import.
   Require `ledger_run_ids` and reconcile them with worker intervals,
   raw samples, boundary counts and the campaign flags. Missing IDs
   cannot support an exclusive classification. Check explicit error
   lists, unique nonempty run IDs, physical audit seeds and the failed
   unit snapshot. Exercise audit reuse, sharing on the last audit,
   a later timeout or OOM and a clean next campaign. Preserve the
   exclusive A5 rule and the §6.2 sensitivity analysis.
3. **Runtime and identity.** Require integer `max_tokens=4096` and
   reject other positive values. Reject a wrong port, substituted lease,
   missing remote directory, second listener or stale prior watchdog.
   Verify TASL-7 lock ownership at every root against the observed
   holder. The renewal copies `lease_held=true`. A matching path alone
   cannot verify occupancy. Retain Compute’s G8-2 checks. Account for
   all 36 planned A5 starts and warm-ups plus recovery costs.
4. **Heartbeat, release and tests.** Exercise a transient failure,
   successful resume, sender exit, identity change, failed marker write
   and all §8.3 release cases. Reject malformed, linked and dangling
   markers. Simulate a partition longer than 20 seconds. Observe
   watchdog release and exit, then a structured loss at the next
   dispatch. Verify the sealed STOP and operator recovery end to end.
   Exercise exhausted monitor retries and a signed reclassification
   with valid, duplicate, stale and mismatched records. Verify that
   identity and authorization errors block recovery under §8.4.
   Verify sidecar inactivity against training
   intervals. Require the [matched suite receipt](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L1725-L1827)
   for the signed base and launch tip with `required_skips=0`. Check all
   [six focused entries](https://github.com/dowlingwong/Agent_paper_B/blob/a9d93b127f4b3844de34dd7d3290cf9572e5abc8/r1/c3/d3c_production.py#L84-L94)
   with zero skips on Linux. Preserve the harness comparison under
   G6-1 while the harness stays at `51c4a169`. Recheck §9 at launch.

**Existing recovery limits.** In harness `51c4a169`,
[`campaign_v2_diff.py`](https://github.com/dowlingwong/autoresearch_harness/blob/51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09/src/autoresearch/trackg/campaign_v2_diff.py#L788)
stops on a lost verification run. Its ordinary worker loop defaults
to two retries. The [manager](https://github.com/dowlingwong/autoresearch_harness/blob/51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09/src/autoresearch/trackg/manager_v2_diff.py#L146)
stops on a transport exception. Neither the default loop nor catching
a STOP implements §8.4. Bind the worker retry setting explicitly.
Test lost verification and transport separately. Preserve the fixed
four-charge verification contract and all terminal STOPs. If the
implementation cannot respect these conditions, return the conflict
for a decision before signing. No automatic replay of a partial pair.

## 9. Review and launch gates

1. **Before signature.** Verify the implementation against
   R1-D3C-PRODUCTION-AUTHOR-RULINGS. Resolve every open field,
   verify the code and synthetic checks in §8.5, bind the Linux
   comparison in §3.4 and reconcile Compute’s proposed bindings.
   Confirm the exact base for the launch comparison. The proposed
   baseline `97417f5e` is an ancestor of the candidate. If the coordinator
   selects `25c9355c`, first integrate that revision, verify ancestry,
   update the pins and repeat the comparison on the exact pair.
   Report the 150 GPU-h line and 111.54 GPU-h central plan to the
   author (§8.1).
   Confirm the frozen policies, all §3–4 pins, §6
   fallback mapping, C6 audit reuse, launch machinery and projection.
   Rehash artifacts and resolve the watchdog conditions. Obtain fresh,
   committed Tier E acceptance of this declaration and the exact code
   under R1-PROCESS-TIERS. The coordinator records the stage decision,
   signature and PLAN row under R1-COORDINATOR-EXPERIMENT-AUTHORITY.
2. **After signature, before production.** Require a healthy TASL-2,
   a free TASL-7 card, fresh proposer and watchdog attestations and
   the complete live Gate A rehearsal in §§8.3–8.5 under separate
   engineering authority. Require a separately reviewed, signed and
   published launch note and binding addendum. Bind the actual production
   driver, wrapper, runtime, argv, hardware, ownership and input hashes.
   Pin every `r1/batch` dependency used by this driver.
   At the final commits regenerate final and launch fixture receipts,
   check identity on all three nodes, exercise sidecar faults and verify
   the cost and audit paths. Require independent launch-commit acceptance,
   matched full paper and harness suites with zero new failures and no
   required test skipped. Smoke-only exclusions confer no new waiver.
3. **Dispatch.** Apply R1-BC-BATCH-POLICY and [BATCH_EXECUTION](../runbooks/BATCH_EXECUTION.md)
   under the signed manifest. Keep each start with all four arms and their
   audits. Preserve order and enforce isolation, reservations, health,
   unique ownership and verified receipts. Resolve existing IDs before
   submitting. No automatic transition from smoke or into analysis.
4. **STOP.** A missing or mismatched pin, invalid seed, failed pairing,
   wrong hardware, unchecked artifact, nonfinite audit or other audit
   failure after §8.2 infrastructure classification, budget
   violation, data-boundary breach or evidence change stops the line.
   A shared-card audit timeout or OOM follows §8.4 instead.
   Preserve and report the scene. The author decides evidence-validity
   STOPs and changes to claims or scope. Keep smoke and campaign data out
   of training and arm selection. Any protected access or supersession
   requires its own authority under R1-COORDINATOR-PROTECTED-AUTHORITY.
