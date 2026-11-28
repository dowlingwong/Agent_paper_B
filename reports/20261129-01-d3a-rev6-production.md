# Compute — `compute/20261129-01` D.3a revision 6 production records: ACCEPTED

**Result: the rev 6 production manifest, exemplar and all 49 chunk records are delivered and
independently ACCEPTED. No campaign or chunk was started; run ID `d3a-prod-20261128-a` remains
allocated and unused. P.4 label-free preflight still waits for Local's guard fix; G.5
`mlab_cifar10` wave 2 finished and its `audits-wave2` chunk 0 is running.**

- Task: `compute/20261129-01` (D.3a revision 6 production records for Local's step (8) handoff),
  with `compute/20261128-24` / `compute/20261126-06` (G.5 main run) continuing.
- Base: `origin/main` `fd7e98f37cf05a89baae20d1d84756753d24cf7e`.
- Deliverable branch: `compute-d3a-prod-rev6-20261129` @
  `722b2e3114f95112e50c133dd00cdf6242b62d59` (B1 fix; first tip `e01b1c0a`).
- Review branch: `compute-d3a-prod-rev6-20261129-review` @
  `6c4bb1ab4b23d6d0c958f308cffe321c38e46562` (based on `722b2e31`).
- Review verdict: **ACCEPTED** — `docs/r1/reviews/D3A_PRODUCTION_REV6_REVIEW_20261129.md`;
  the only B1 was the two ignored `*.log` captures; both were force-added, both seals verify
  root **75/75** and captures **15/15**.

## What is delivered

| Object | Value |
|---|---|
| Record | `docs/r1/reports/d3a_production_rev6_20261129/` |
| Manifest | `8ddc723dc4616fd867b05994d77ff398e7df07c6dfc1256163e6810e673ce257` |
| Exemplar (`A0/digits_mlp`) | `3c588d9bd9c74b5cf350745b758d04b4f94e11ce550f584624b79dd1ad6bcbd9` |
| 49-record matrix | `ff1675456b77006be990a6968e9b40bc4370d42ced69d5dda6e0b9c684c2ce83` |
| Run-ID ledger | `462085f88a7e58a89af7f66cfdc7ba4b7026bae232e2b7a8653a0a9548fba8bc` |
| Root `SHA256SUMS` | `ab7e7a03ecbfbd7648662f142eb0968680fd0ed656b0611943b9666ea826212e` |
| `captures/SHA256SUMS` | `05ab8e1cd9f7caae74e53a4cc38009cfc8198c0152bc9e71829b8c2212bab362` |
| Record document | `ecef5dc9d837b1fc1ad9e4ca5d53d9c35340e84515e842d8557b76c52bab7ab7` |

The manifest binds frozen revision 6
`docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md` (`a3026628…`), the G2 constants
(`4f5f686b…`), noise summary (`3d12ce05…`), P3 split (`b5967dd7…`) and design source
(`0d696535…`). All 49 launch records carry the new manifest digest and the signed direct-route
environment; the root exemplar and `launch_records/A0__digits_mlp__r0.json` are byte-identical.

## Checks

| Check | Result |
|---|---|
| `check_records.py` against a clean `fd7e98f3` checkout | PASS: manifest `8ddc723d…`, 49 records |
| `test_d3_endpoint_guard.py` | 23 passed |
| `test_d3_launchers.py` + `test_d3_g1_chunk.py` + `test_d3_adapter.py` + `test_d3_g8_accounting.py` | 97 passed |
| `render_records.py` twice | byte-identical 49 records |
| `environment_pin.py` positive | PASS: interpreter `ff9b2ac4…`, shim `1737028c…`, packages match |
| `environment_pin.py` wrong shim / driver wrong interpreter | exit 89 before any lease; refusal records kept |
| Scoped affinity proof | parent and child both `Cpus_allowed_list: 16-31` in `MemoryMax=20G` cgroup (`memory.max=21474836480`) |
| Endpoint guard | unchanged `a1ef4184…` at `4196ec47`; 23 tests pass |
| No chunk / run ID | no `*d3a-prod-20261128*` run directory; ledger `allocated_unused`, `used_by: []` |

The driver now checks the signed venv interpreter, resolved interpreter hash, audit-shim tree
(exact rev 6 `find … | sort -z | sha256sum` basis) and four package versions **before any lease or
server**, and runs the chunk as `systemd-run … taskset -c 16-31 python -m r1.c3.d3.campaign_chunk`
so workers inherit CPUs 16–31. It also refuses if the manifest's `route.cpu_affinity` differs.
Five orphaned `fake_llama.py` endpoint-guard test servers from earlier runs were stopped and
recorded (`captures/orphan_cleanup.txt`).

## What happens next

1. Local binds `paper_commit` to the published launch commit and `run_id` in the D.3a note, and
   re-runs P10/P11 at that SHA.
2. The author signs P9; the coordinator publishes the D.3a note byte-identically on `main`.
3. Only then does a chunk launch, after the strict note check, `validate --launch`, the canonical
   leases, the empty/foreign-card check and the endpoint guard. G.5 has the TASL pair first.
4. No D.3a chunk or production run ID is consumed by this engineering record.

**Decided alone:** to build a fresh rev 6 record directory rather than patch the rev 5 engineering
captures; to make the environment pins part of the manifest hash chain; to enforce the pins before
any lease; to apply `taskset` inside the existing 20G scope and prove child inheritance; to keep
the reviewed endpoint guard and chunk argv unchanged; and to leave the run ID unused.

**Rows (g) acknowledged:** placement free within the rows; no request edited for a slot; no
wall-clock limit decided anything; no sealed/test/label value read; no other user's process
touched. The G.5 wave held CPUs 0–7 and the GPU; the affinity checks used the canonical CPU lease
and no GPU lease.
