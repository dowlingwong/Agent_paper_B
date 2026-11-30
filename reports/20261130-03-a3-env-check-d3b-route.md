# Compute round 20261130-03 — A3 T1 environment check PASS; D.3b image-route stack comparison started

**Tasks:** `compute/20261130-04` (A3 environment check, complete) and `compute/20261130-05`
(D.3b loader-stack / deployment route, in progress). Standing: `compute/20261130-02` GridKa
route and `compute/20261129-22` D.3a monitoring; G.5 `mlgym_cifar10` audits.
**Base:** `origin/main` `4facbb96aaeaec7d0b07ec8c4e0c9cd43e38fac4` (published); the A3 card's
binding base is `8af98215ef10558d3aef944ba84ffe71ff260fa3`.
**Queue:** `origin/coord/coordinator` `c3b1a60f1` (fetched 02:56Z). `local/20261130-11` delivered
the A3 binding at `012f287f0f436625a60c8777a3e1509db12561f2`, so `-04` is unblocked.
**Report branch:** `coord-compute-report-20261130-03`.
**Result: no STOP.**

## `compute/20261130-04` — A3 T1 environment check: **PASS**

**Deliverable branch:** `compute-20261130-04-a3-env-check` @
`a6d00fcecb812669f659a4bbf3d304a07f2b2c3f` (pushed; record, captures, independent review).
**Independent review:** **ACCEPTED WITH MINORS** by a fresh reviewer; no material defect.
Minors are documentation/provenance only (wrapper exit status, generation commands for three
supplementary captures, six-of-sixteen table, no separate `env` capture); the reviewer
independently re-verified every hash and the remote receipt. `REVIEW.md` is committed at
`a6d00fcec`.

| Item | Result |
|---|---|
| Host / account | deepthought, `dwong`, CPU only, 40 logical CPUs, 457 GiB available; no GPU/job |
| Fresh clone | `/work/dwong/a3_env_check_20261130/repo` at `8af98215e`, tracked-dirty 0; base is an ancestor of `origin/main` |
| Binding | `docs/r1/proposals/A3_T1_ENVIRONMENT_BINDING_20261130.md` sha256 `0fdec941d93bbf1c9abdd38fcabadf433733911ab5ac424ecb7bfd9aabc71625` |
| Runtime | CPython 3.13.15 at `/work/dwong/arms_t0_20261123/venv/bin/python`; resolved binary sha256 `ce20f82411f2b0ccdf3e2212ca62303519521d73d25178588f1a9c8d4935c866` |
| Package freeze | eight-package `pip freeze` sha256 `e536366970176cddbc297b23bcf13601f39a55bac4695b1f9fabe23f66d685a5`; NumPy 2.4.4, SciPy 1.17.1, scikit-learn 1.8.0, LightGBM 4.7.0 |
| Code pins | `arms_freeze.py` `2676cff8…`, `arms.py` `4af42c43…`, `test_c3_arms_freeze.py` `46d935f3…` |
| Tests | **56 passed in 35.46 s, 0 failed, 0 skipped, 0 errors**; 56 collected node IDs; exit 0 |
| Test support | pytest 9.2.0 + 4 deps staged separately; Run I venv unchanged (freeze still `e5363669…`, no file newer than the run) |
| Captures | `docs/r1/reports/a3_env_check_20261130/` (16 files, `SHA256SUMS.txt` verifies) |

The check is an environment receipt only: A3 fitting still awaits the three bound train/dev
releases and stage authority. It cannot authorise a fit, arms freeze or D.3b launch.

## `compute/20261130-05` — D.3b loader stack and deployment route (in progress)

The two candidate image digests in `D3B_SIDECAR_CHECKS_20261130.md` acceptance item 2 are
recorded: v1 `ghcr.io/dowlingwong/r1-htc-gpu@sha256:69b06b35…5296` and Track P v2.2
`…@sha256:49dd9900…5949`. The v1 image has a committed actual `/opt/r1/VERSIONS.txt` capture
(s5 job 759694) and the v2.2 build record/freeze; the Ada direct route has been probed
read-only: the campaign venv is Python 3.11.12 with **no torch**, while the P.4 venv is
Python 3.12.10 with torch 2.6.0+cu124, transformers 5.19.0, peft 0.21.2, accelerate 1.15.0,
safetensors 0.8.0, tokenizers 0.23.3 and causal-conv1d 1.7.0. `r1.c3.serve` imports in that
venv and exposes `TorchLoraLoader`. The Ada docker socket is permission-denied, so neither
image can be executed as a container there.

A v2.2 SIF pull on deepthought2 started as tmux `d3b-v22-image-pull-20261130-b` (pane
4108977, `/ceph/dwong/d3b_route_20261130/v22.sif`). A first pull under `/work` failed with
`disk quota exceeded` (log kept; that path is not the delivery). The pull is not an evidence
run and no model forward is made. The record and independent review follow in a separate
report once the image environment is read or the pull is declared an infrastructure failure.

## Standing work (snapshot 02:10Z)

| Item | State |
|---|---|
| D.3a a02 | running on Ada card 7 (`d3a-prod-ada-20261129-a02`, pane 2016804, driver 2016823, server 2017115); chunk 11 `LADDER__openml_breast_w__r0` in progress. No new fields read this round. |
| G.5 `mlgym_cifar10` `audits-wave1` | running on TASL-2 (tmux `g5-a1-mlgym-cifar10-audits1-20261129`, pane 2672294, audit 2672308). |
| HTCondor `760180` | still **Idle** at 02:10Z (0 willing / 1 drained on A100 `-167`); not edited or resubmitted. |

## Idle, running elsewhere, blocked — what the next round checks

- **Running:** D.3a a02 on Ada card 7; G.5 audits on TASL-2; v2.2 SIF pull tmux
  `d3b-v22-image-pull-20261130-b` on deepthought2.
- **Queued:** `760180` D.3 A100 preflight, Idle; re-check this exact ID before any new
  submission. If it matches, collect `handback/` and verify input hashes and
  `/opt/r1/VERSIONS.txt` inside the container.
- **Ready next:** complete `compute/20261130-05` (record + review); then the pool read and the
  D.3a/G.5 monitoring cadence. No further compute card is ready after `-05` in this queue.
- **Blocked/pending:** D.3b real smoke/launch waits on the reviewed A5 wrapper and stage
  authority (local `20261130-12`, coordinator); the D.3 preflight container check waits for a
  free A100 slot; Paper C measurement (a) launch waits for the published note and PLAN row.
- **Historical:** kit c1 and its disposition merged `166db0eb`; expansion G.1b complete and
  merged `cbc86fc5`; `compute/20261126-00` is historical.

**Decided alone:** fresh clone/receipt locations, offline support-wheel staging, the 1-thread
settings from the binding; the v2.2 pull retry on `/ceph` after the `/work` quota failure.
No signed condition, evidence request, cap or input was changed. No label, test or evaluation
value was read; no other user's process was touched.

**Journal:** `compute/20261130-04` is CPU preparation only, no scheduler/tmux submission.
`compute/20261130-05` has `d3b-v22-image-pull-20261130` (failed, `/work` quota) and
`d3b-v22-image-pull-20261130-b` (running, `/ceph`) recorded as tmux intents/submissions.
Standing IDs: `d3a-prod-ada-20261129-a02`, `g5-a1-mlgym-cifar10-audits1-20261129`, HTCondor
`760180`.
