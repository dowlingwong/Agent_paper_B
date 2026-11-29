# Compute round — D.3a launch STOP at the endpoint guard; G.5 `mlab_ogbn_arxiv` campaign PASS and audits-wave1 running

**Tasks:** `compute/20261129-18` (D.3a launch — **STOP**) and `compute/20261126-06` with
`compute/20261128-24` (G.5 main run on the TASL pair — campaign PASS, `audits-wave1` running).
**Base:** `origin/main` `d072fc3b53a6b1ccbc7ff2986c38a55154843b5a` at the queue fetch; the D.3a launch base was
`76f7d6055d4486c508dd6fe1e8d8dd135d088bef`.
**Deliverable branch:** `compute-20261129-18-d3a-launch-stop` @
`4260d6a59a8eb3e11a2673894e532a7b5934af43`. **Report branch:** `coord-compute-report-20261129-29`.

**Result: D.3a launch STOP, no campaign started, production run ID not consumed.** The signed note, paper commit,
P10/P11, 49 production records, environment pin, reviewed cache and the empty Ada card 7 all passed; the reviewed
production driver then failed its own endpoint guard at `compute_app_pid` (rc 90) before any chunk. The scene is
sealed. G.5 `mlab_ogbn_arxiv` `campaigns-wave1` finished clean (`stop: null`, 0.6215 GPU-h); its
`audits-wave1` is running on TASL-2.

## `compute/20261129-18` — D.3a launch STOP

| Item | Value |
|---|---|
| Signed note | `docs/r1/authorizations/d3a_20261129.md`, sha256 `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a`; `approved: true`, `run_id d3a-prod-20261128-a`, `paper_commit 421559da…` |
| Frozen rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Launch checkout | HEAD `421559da246170f3dcc53a815f5151b58821d6fb`; authority files overlaid byte-for-byte from published `main`; outside-`docs` diff vs `421559da` empty; `r1/` clean |
| P10 / P11 | PASS (160 seeds 20010–20801); 53 tests + 18 subtests passed at the paper commit |
| Production records | 49/49 validated by `load_manifest(check_files=True)` and `validate_deployment_launch`; manifest `2b7e4470…`; seal `364ce1f5…` |
| Cache | `read_data_cache` total `3843b53c…`, all six node trees equal the published MANIFEST |
| Environment pin | PASS; interpreter `89b2f516…`, shim `b69a44d0…`, packages 2.4.4 / 3.0.3 / 1.8.0 / 1.17.1 |
| Ada card 7 | `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, 5 MiB used, 0 apps; both leases free; 1.6 TiB free |
| Driver | `production_driver.sh` sha256 `186ad2ff…`; env PASS, leases taken, probe rc 0, server ready pid `1671758` |
| Guard | **STOP** `compute_app_pid` at `ready`: nvidia-smi did not list the server PID exactly once as a compute process; `STOP.json` `8b718075…`, `rc 90` |
| Scene | `/data1/zli538/paperb_d3a_20261129/work/d3a_prod_launch_20261129/driver_launch_20261129`; final seal `5a984495…` |
| Run ID | not consumed: no chunk directory, no campaign/audit, `run_id_ledger.json` `e387d112…` `state: launch_stopped_before_campaign`, `used_by: []` |

**Diagnosis.** The reviewed production driver starts the server without pinning it to the leased card:
`taskset -c "$CPU_AFFINITY" "${SERVER_ARGV[@]}" &`. The Ada P7 engineering script, which used card 7
successfully, set `CUDA_VISIBLE_DEVICES="$GPU_INDEX"` on the same server command. With the variable unset the
server is not bound to the manifest's card 7, and the endpoint guard correctly refuses. P7 did not run the
endpoint guard, so engineering did not catch this. The STOP is recorded, not worked around: no unreviewed driver
change was applied and no relaunch was attempted.

**What happens next.** A reviewed unit on `production_driver.sh` must derive the card index from the canonical
lease (or the manifest UUID) and export `CUDA_VISIBLE_DEVICES` before server start, then prove the endpoint guard
against a live server. The signed manifest, route and pins need not change; the coordinator decides whether the
driver hash enters the launch record and whether the relaunch reuses attempt `a01` or opens a new attempt. The
production run ID stays unconsumed until that relaunch.

## G.5 main run — `mlab_ogbn_arxiv`

| Item | Value |
|---|---|
| Campaign | `campaigns-wave1` **PASS**; `stop: null`, `engine_rc 0`, 0.6215 GPU-h, `2026-11-29T16:33:43Z`–`17:11:00Z` |
| Attempt | `…/mlab_ogbn_arxiv/campaigns-wave1/attempt-1`; `out.tar` `ddfd116e…`, `job_record.json` `1682ebc1…`, `SHA256SUMS` `05825b73…` |
| Checkout / note / spec | `2178bc6e`; note `4000c1db…`; spec `7dcc5815…`; server record `8069cc55…` |
| Audits | `audits-wave1` running: tmux `g5-a1-mlab-ogbn-arxiv-20261129-c`; pane `2458317`, wrapper `2458319`, `g5_tasl.py` `2458331`, `audit_g5` `2458655`; chunk-0 attempt-1; card `GPU-4d623e76-…`; node log `_logs/mlab_ogbn_arxiv-20261129T172315Z-2458319.node.log` |
| TASL-7 | proposer `llama-server` still holds the card (pid `3096456`, ~21.6 GiB), so the audit's later TASL-7 chunks wait for the server to stop; chunk 0 runs on TASL-2 |

The launch first refused twice with no job: (1) stale local `origin/main` in the `2178bc6e` checkout (fixed by
`git fetch`, HEAD unchanged), and (2) an unwrapped `g5_tasl.py run` whose CPU affinity was all 32 CPUs instead of the
node's 0–7. The successful launch used the reviewed `t1_tasl_node.sh g5 … audits-wave1 - --enable` wrapper, which
applies the CPU set and scope. Both refusals created no attempt directory and are recorded in the journal.

## Tests and review

- D.3a: P10 `d3_verify_namespaces` PASS; P11 `test_d3_analysis.py` 53 passed + 18 subtests; all 49 production records
  pass the real `validate_deployment_launch`; environment pin PASS; cache tree PASS; endpoint guard is the launch's
  acceptance check and it stopped the launch.
- G.5: the signed note's `check-note`/`validate` gate runs at every `t1_tasl_node.sh` start; the campaign's own
  `job_record` and wave checks are the acceptance checks. No `r1/` code changed in this round.
- **Review verdict:** no separate review of the STOP record; the launch-binding review
  (`docs/r1/reviews/D3A_LAUNCH_BINDING_REVIEW_20261129.md`, ACCEPTED) and the signed note's P1–P11 stand. The G.5
  launch uses the reviewed wrapper and gate; no new code unit.

## Queue and next round

| Item | State | Next |
|---|---|---|
| `compute/20261129-18` | **STOP** (endpoint identity) | reviewed `production_driver.sh` fix + endpoint-guard test; then a new launch attempt |
| `compute/20261129-19` (E-INT short shape measurements) | **blocked** | card says after D.3a has launched; D.3a is stopped, so keep pending behind the D.3a relaunch |
| `compute/20261126-06` G.5 `mlab_ogbn_arxiv` | **running** | `audits-wave1` chunk 0; on `NODE_EXIT=0`, `wave-checks --wave 1`, then `campaigns-wave2` |
| G.5 addenda, TASL-7 audit chunks, P11 TASL-2, houseprice | blocked | G.5 main run / TASL-7 server lease |
| `compute/20261128-03` D.3 HTCondor preflight | blocked | no startable GPU slot; next pool read ≥18:55Z |

**Journal.** `compute/20261129-18` intent + submitted (`d3a-prod-ada-20261129-a`, pane `1671542`, driver `1671554`,
probe `1671733`, STOP recorded in the report). G.5 `compute/20261126-06`: `g5-a1-mlab-ogbn-arxiv-20261129` and
`…-b` submitted with their refusals; `…-c` submitted with the running audit IDs. No pending intent.

**Decided alone:** to use the B.2 docs-only authority overlay on `421559da` (the card's tree-equals-outside-`docs`
condition); to stage the reviewed screening cache at the manifest's `data_cache_root` and install the climate/sonar
caches into the two harness node placeholders; to bind the signed production run ID into the 49 launch records and
write a production run-ID ledger; to seal and report the endpoint STOP rather than retry with an unreviewed driver
change; to repair the stale `origin/main` of the unchanged `2178bc6e` G.5 checkout by `git fetch`; and to relaunch
G.5 with the reviewed node wrapper after the unwrapped-affinity refusal.

**Rows (g) acknowledged:** no request edited to get a slot; no sealed/test/evaluation value read; no other user's
process or file touched; no `main` push; no deletion.
