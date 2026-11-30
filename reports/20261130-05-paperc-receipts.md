# Compute round 20261130-05 — Paper C (a)/(b) live receipts: CPU windows free, Ada proposer bound, forward origin open

**Task:** `compute/20261130-07` (Paper C (a)/(b) live receipts for the joint signature packet; label-free;
no Paper C measurement was launched).
**Base:** card base `449f0f8116d0adb4cf7f35b96e49b3ac8958a276`; branch point
`b89777dfb7425c47938cdc3a75d5ec78ef0d8cd6` (`origin/main`; the later `local-20261130-12` merge adds the
D.3b A5 wrapper, not a Paper C artifact — the two drafts and the (b) spec are byte-identical to the card
base).
**Report branch:** `coord-compute-report-20261130-05` (appended to `coord/compute`).
**Result: receipts delivered; no Paper C measurement launched; no server left running. One open
dependency: the deepthought-origin loopback forward is blocked by SSH authentication.**
**Deliverable:** `compute-20261130-07-paperc-receipts` @ `b6fe9ca3537ac54fe935d88bb507f6c3e70482fe`; independent review
**ACCEPT WITH MINORS** (`REVIEW.md` sha256 `fb05719808b2cdaed3d1b952c84d8ba3a23c60972c91a3975fc7d3a570d38292`;
original review `58aadcee…` on `d0af92870`, plus the re-check addendum; **final re-check PASS** at
03:16–03:17Z). **Review findings
F1–F11 applied**: the 2,772→2,520 population correction, the (b) one-root/16-worker-cap wording,
the explicit-seed vs D26 `manager_seed()` relabel, the final-log/loaded-library hashes, exact request
bodies, worker-fingerprint and tunnel/dispatch captures, and the exact SSH-option auth capture. The two
material items remain launch-time conditions, not signature blockers: forward origin, and `/work/dwong`
space.

**Required hashes:** `RECEIPT.md` `b88cb63352cbde2241593f1657fcab49a45ff8cbbf515f0a6d77a5a33615ce4e`;
`REVIEW.md` `fb05719808b2cdaed3d1b952c84d8ba3a23c60972c91a3975fc7d3a570d38292`;
`captures/SHA256SUMS` `cbb4f2e83fc559944aa11133e56c6133c68c912ad5a23ae94849c5a290cf35d5`;
runtime `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`; GGUF
`2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`; server launcher
`1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`; harness `providers.py`
`46aa8eee…`, `langchain_client.py` `307352c9…`, `langgraph_manager.py` `a71b7a52…`,
`test_r1_cache_prompt.py` `231c3a8c…`.

## `compute/20261130-07` — what was delivered

The full receipt is `docs/r1/reports/paperc_joint_receipts_20261130/RECEIPT.md` on the deliverable
branch, with 16 sealed captures (`captures/SHA256SUMS` sha256 `cbb4f2e83fc559944aa11133e56c6133c68c912ad5a23ae94849c5a290cf35d5`). The card's two receipt classes:

| Receipt | Result |
|---|---|
| (1) deepthought CPU windows for (a) and (b) | **available**; Paper B has no deepthought CPU demand now. 40 logical CPUs `0–39`, affinity width 40, load `1.33/0.79/0.53`, `vmstat` idle 92–100 %, 457 GiB RAM available; 16 workers leave ~22.7 logical CPUs idle (≥ 10). Runtime `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`, 16 workers, worker `python3` `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (3.13.15), NumPy 2.4.4 / SciPy 1.17.1 / scikit-learn 1.8.0 / pandas 3.0.3, `package_list_sha256 a089bbf1…`; (b) `expected_worker` equals the runtime object and the runner is one root at a time (`concurrent_roots: 1`). |
| (1) filesystem receipt | `/tmp` 73.24 GiB free / 153,654,292 inodes; `/ceph` 331.25 TiB free (inode limit not reported); **`/work/dwong` only 4.48 GiB free (98 % used) / 9,394,735 inodes**. (a) output/seal go to `/ceph`; (b) keeps the spec's `/work/dwong` output parent, which is tight but text-only. All proposed fresh paths are absent. |
| (2) (b) proposer binding | **live PASS** on spare Ada card 2 `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154`, lease `/data1/zli538/r1_locks/gpu2.lock`, port 18095, GGUF sha256 `2959c1b0…`, server sha256 `1d01aca7…`, exact D.3a argv, `cache_prompt=false`, explicit-seed repeat equal (10,901,000; **not** a D26 value), D26 `manager_seed()` formula check, thinking off, endpoint reached from deepthought. Server stopped; card 2 empty; lease free. |
| (2) loopback forward | **tested only as a compute-worker two-hop** (Mac `-L 18095→Ada:18095` + Mac `-R 18095→deepthought`). A direct **deepthought-origin** forward fails: `ssh zli538@ucrtasl` and `ssh dowling@ucrtasl` from deepthought both return `Permission denied (publickey,…)`. No key was added or read. |

### The one open dependency

The spec's transport string is **functionally met for the tested window** by the two-hop route, but
origin/ownership remains a launch condition: the route depends on the Mac worker's processes staying up. A self-contained deepthought-origin forward needs a credential decision (a
restricted SSH key/account on Ada) — Level 2 if a credential is added. **The joint signature needs
either (i) that credential authorisation, or (ii) acceptance of the tested two-hop route for this
development run.** This is a launch-time dependency, not an evidence-validity STOP: no Paper C measurement or campaign ran; the only remote job was the temporary binding server, stopped.
The `/work/dwong` 4.48 GiB free space is a second signature-time check (estimate or move `paths.out` to
`/ceph`; no files were deleted).

## Checks and tests

No repository code changed, so no `r1/tests` suite was run. Independent checks: sha256 of both drafts,
the (b) spec, `RUNTIME.json`, `incumbent_audits.py`, `guarded_first_accept.py`; runtime object equality;
live GGUF/server hashes; `/v1/models`; two 200 completions with `timings.cache_n = 0` and
`cached_tokens = 0`; two equal D26-seeded completions; lease-held/free tests; stop-state verification
(server pids gone, Ada and deepthought 18095 closed, card 2 empty, tmux gone). The temporary binding
server is the only remote job of this task; it was stopped. No label, test or evaluation value was read.

## Standing Paper B work (snapshot 03:13Z)

| Item | State |
|---|---|
| D.3a a02 | **15 / 49** chunks complete (chunk 16 `A0R__openml_climate__r0` running since 03:10:13Z on Ada card 7, driver `2016823`, server `2017115`); 270 / 882 campaigns; 5,328 / 17,640 charged runs; **8.6663 GPU-h**; **502 charged failures = 9.42 %** vs the 18.53 % stage STOP; no STOP |
| G.5 `mlgym_cifar10` `campaigns-wave2` | TASL-2 pid `2774229`; **7 / 8** instance histories at 03:19Z; TASL-7 proposer `3096456` up (21,538 MiB); no STOP |
| HTCondor `760180` | **Idle** (owner `dwong`, JobStatus 1); not edited or resubmitted; `-167` has no free A100 slot |
| Paper C joint packet | waits on this receipt; local then fills the final (b) spec digest and the two review pins and obtains the joint Tier E re-check; both notes remain `approved: false` |

## Queue, idle, blocked — what the next round checks

- **Queue:** the coordinator's 04:15 round (`0699cecba`) has no compute card after `20261130-07`;
  `-07` is delivered here. The coordinator says the joint packet waits on these receipts.
- **Running elsewhere:** D.3a a02 (Ada card 7, chunk 16; seal/report a STOP; on `chunk_rc=0` the next
  chunk starts automatically); G.5 `campaigns-wave2` (TASL-2 pid `2774229`; on `NODE_EXIT=0`, seal `campaigns-wave2`, launch
  `audits-wave2`; after `audits-wave2` `NODE_EXIT=0`, run `g5_tasl.py wave-checks --node mlgym_cifar10
  --wave 2`, then `seal-node`, then the next node in spec order `mlgym_fmnist` `campaigns-wave1`);
  HTCondor `760180` Idle.
- **Blocked/pending:** the (b) forward-origin decision (above); the `/work/dwong` space check; the joint
  Tier E review and the author's signature; D.3b launch waits on arms freeze and the sidecar smoke;
  `/work/dwong` is 98 % full and must not be cleaned by compute.
- **Idle:** deepthought CPU (40 CPUs, ~99 % idle; no Paper B CPU process), Ada cards 2/4/5/6, TASL-7
  remains the G.5 proposer.

**Decided alone:** card 2 among the empty Ada cards; port 18095; the temporary label-free server for the
binding test; the compute-worker two-hop forward as the available transport; `/ceph` for the (a) output
because `/work/dwong` is full; example attempt ids. No signed condition, evidence request, cap, lease,
input or spec bytes were changed.

**Journal:** `compute/20261130-07` — `paperc-b-forward-deepthought-20261130-a` (transport test,
replaced), `paperc-b-forward-deepthought-20261130-b` (endpoint), `paperc-b-proposer-binding-20261130-a`
(Ada server). No HTCondor job, no Paper C campaign.

**Push note:** the first push of the corrected report to `coord/compute` was rejected by the remote
(`failed`, not a non-fast-forward; `git merge-base --is-ancestor` showed the remote tip was an
ancestor). An immediate retry fast-forwarded `7e05634fa` → `d1e9f08de`; the report branch backup
`coord-compute-report-20261130-05` carries the same tip. No force push.
