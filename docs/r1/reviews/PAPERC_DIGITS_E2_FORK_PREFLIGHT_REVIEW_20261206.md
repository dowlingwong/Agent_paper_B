# Independent tier-E review — Paper C digits E2 paired-fork inert preflight (compute/20261206-01)

**Candidate.** Branch `compute-20261206-01-fork-preflight`, tip
`fcdb2a85fb2bf97069b3f56c2fa2cc8c2f26c2d7` (one commit on published `main`
`22371c71eec81079f8d19a908e4147d5712bc4b6`; merge-base = `22371c71`). The commit adds 76 files under
`docs/r1/reports/paperc_digits_e2_fork_20261205/` and nothing else.

**Authority.** PLAN §10 `R1-PAPERC-E2-FORK-A` (5 December 2026 (b)), preparation only. Task card
`tasks/compute/20261206-01-paperc-fork-preflight.md` (`coord/coordinator`). Package: draft note
`docs/r1/authorizations/PAPERC_DIGITS_E2_FORK_AUTHORIZATION_DRAFT_20261205.md`, spec
`docs/r1/proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json`, manifest
`paperC/seeds/digits_e2_fork_manifest_20261205.json`, runner `paperC/src/paperc/e2_fork_run.py`
(+ `e2_fork.py`, `e2_pilot_run.py`, `e2_route.py`).

**Method.** Fresh clone; all checks from committed bytes and code. No sealed payload, credential or
host was opened. I re-rendered the spec independently from a detached worktree at the bound commit.

## Verdict

The preflight is real, bound and inert, and `PREFLIGHT.md` carries every line `authorize()` checks,
each exactly once, with values that match the draft note and the spec. No finding would make the
signed launch fail closed or pass wrongly. Three MINOR findings: claims in the record that the
committed evidence does not support, and a projection gap for the author's launch decision.

## 1. Real `--preflight` path, bound commit, exact spec, bound host, inert

| Check | Result | Evidence |
|---|---|---|
| Spec bytes = package | PASS | `fork_spec_ec2fb159.json` is byte-identical (`cmp`) to `docs/r1/proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json`; host `spec.sha256` = `ec2fb159…95026` |
| Render reproduces spec | PASS, **independently reproduced** | I ran `python3 -B -m paperc.e2_fork_run --render` in a clean detached worktree at `d5892031942b29b5b36e84011f6f3b2b29152466` (CPython 3.11.5): output SHA-256 `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026`, the same as the committed `rendered_spec.json` |
| Bound executable | PASS | `paper_commit.txt` = `d5892031…`; the driver STOPs unless HEAD = `d5892031` and the porcelain is clean; `d5892031` is an ancestor of `main` `22371c71` and of the tip |
| Spec pins vs published trees | PASS | all 23 `spec.pins` SHA-256 match the blobs at `d5892031`, `origin/main` `22371c71` and the tip (`authorize()` re-checks this against published `main` at launch) |
| Real runner path | PASS | `preflight.log` shows the command `-m paperc.e2_fork_run --preflight "$SPEC"` from `$PAPER`; stdout is the runner's `{"result": …}` envelope with `dispatch:false`, `paper_commit` `d5892031…`, `spec_sha256` `ec2fb159…`, `manifest_sha256` `055a64c8…2d5d`, `attempt_id` `20261205T0000Z-fork01`; `preflight.err` empty; `PREFLIGHT_RC=0` |
| What RC 0 proves | PASS | In `run()` every check raises before the `preflight` return: module origin, `render == raw`, host `deepthought2`, harness commit `a3fedbbd` and clean `src`/`nodes/digits_mlp`/`configs/nodes`, node metric/direction, NumPy 2.4.4 draw runtime, starting-config digest, worker-runtime probe, canonical parents, unused `output`/`scratch`/`sealed`, and one `RecoverableRoute.ready()` admission read |
| Bound host | PASS | `host.txt` `deepthought2`; admission `cpu_host`/`server_host`/`proposer_host` `deepthought2` |
| Inert: no dispatch | PASS | Code: with `preflight=True`, `authorize()` is skipped and `run()` returns before `roster.lock`, `execute_cohort`, any journal or manager import. `runtime_guard` and `check_watcher` only read |
| Inert: no attempt roots | PASS | `attempt_roots_after.txt` (both attempts): ABSENT for the three attempt paths |
| Inert: no manager call | PASS | `server.log` (both attempts) has no slot/prompt-processing line between `listening` and `cleaning up`; the server saw only `/health` and `/v1/models` |
| Inert: no collection | PASS | no worker execution beyond the interpreter/package probe; no charge or journal written |

The admission in `preflight.out` is semantically identical to `captures/admission_ready.json`
(same `checked_utc` 00:15:48Z, same server/watcher PIDs and start ticks), so it was a single read
inside one watcher heartbeat.

## 2. `authorize()` lines in `PREFLIGHT.md`

`authorize()` (`e2_fork_run.py` l.72–112) requires, for the published file at the signed note's
`preflight_path`, the set `{Verdict: ACCEPTED, Code-Commit: <spec.paper_commit>,
Spec-SHA256: <sha(raw)>, Attempt-ID: 20261205T0000Z-fork01, Manager-Bound: 9600, CPU-Bound: 4344,
Dispatch: false, Paper-B-Window: ACCEPTED}` to be a subset of `record.decode().splitlines()`.
I simulated this on the tip bytes:

- All eight lines are present as **whole lines** (inside a fenced block, which does not matter to
  `splitlines()`). Each prefix occurs exactly once, so there are no conflicting lines. There is no
  CR and no trailing whitespace.
- `Code-Commit: d5892031942b29b5b36e84011f6f3b2b29152466` = `spec.paper_commit`.
  `Spec-SHA256: ec2fb159…95026` = sha(spec).
- The file sits at `docs/r1/reports/paperc_digits_e2_fork_20261205/PREFLIGHT.md`, which equals both
  `PREFLIGHT` in the runner and `preflight_path` in the draft note.
- The review leg also passes: `docs/r1/reviews/PAPERC_DIGITS_E2_FORK_BINDING_REVIEW_20261205.md` on
  `main` (SHA-256 `a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64`) contains all three
  required lines.

**Launch implications (not findings against Compute):**

1. `authorize()` cannot tell who wrote `Verdict: ACCEPTED`, and here the preflight author wrote it.
   The real acceptance gate is the `R1-PAPERC-E2-FORK-LAUNCH` row, which must contain the preflight
   SHA-256. That row should bind exactly
   `7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031`, the bytes this review accepts.
2. Any edit to `PREFLIGHT.md`, including fixes for MINOR-1/2 below, changes that digest. Record the
   corrections in this review and leave `PREFLIGHT.md` unchanged. If it is amended anyway, it needs a
   delta re-check, and the LAUNCH row must bind the new digest.
3. `PREFLIGHT.md` must be on published `main` before launch, because `authorize()` reads
   `git show <published>:<path>`.

## 3. Paper B-safe window and cost/resource receipt

| Claim | Evidence | Status |
|---|---|---|
| Card 0 empty at start | `gpu_before.txt`: card 0 0 MiB; apps list only pid 847292 on card 1 | evidenced |
| Ours at ready | `gpu_at_ready.txt` 21,569 MiB card 0; `gpu_apps_at_ready.txt` pid 860915 (our server) 21,560 MiB | evidenced |
| Freed after | `gpu_after.txt` card 0 0 MiB; `port_after` PORT_CLOSED; `lease_after` LEASE_FREE | evidenced |
| Foreign process untouched | pid 847292 on card 1, 13,598 MiB before, at ready and after (both attempts); the driver kills only `$SRV`/`$WATCH` | evidenced |
| GPU lease | the precondition `flock -n` passed; the server subshell holds `gpu0.lock` under `flock -n 9`; the watcher reaches `ready` only if the lease is held (`e2_route.py` l.380); `LEASE_FREE` after | evidenced |
| Affinity | server, server-at-ready and watcher `Cpus_allowed_list: 0-62`; admission `affinity` 0..62; `runtime_guard` requires 11 ≤ size < 64 = spec 63 | evidenced |
| Load | 7.85 before, 7.95 at ready (ceiling 64) | evidenced |
| Paper B processes | `paper_b_procs_before.txt` empty. Independently, the watcher's `ready` state requires `paper_b_procs()` to be empty (`e2_route.py` l.404, same token list), and `runtime_guard` requires `paper_b_clear: true` | evidenced |
| Paper B queue | the record cites queue `coord/coordinator` `7b38fd329`, where no Paper B card is dispatched to deepthought2; the T1 rerun STOP was merged and the T1 reading decision was still with the author | consistent, asserted only |
| 128 CPUs / 1,006 GiB RAM; `/ceph` 329 T, `/tmp` 596 G free; HTCondor job `760193.0` held | **no capture** | see MINOR-1 |
| Window 00:15:43Z–00:15:53Z, about 10 GPU-s | `preflight.log` start/exit, `FORK_PREFLIGHT_ELAPSED_S=10` | evidenced (attempt-2 only; see NIT-1) |
| Projection within ceilings | 9,600 × 7 s = 18.67 h; 4,344 × 30 s = 36.20 CPU-core-h, matching the draft. The preflight consumed 0 calls and 0 executions | arithmetic verified; see MINOR-3 |

## 4. Manifests and ignored files

- `shasum -a 256 -c SHA256SUMS`: **75/75 OK** in a fresh clone.
- The 75 listed paths are exactly the tracked files in the directory, minus `SHA256SUMS` itself.
  No listed file is missing and no tracked file is unlisted.
- Eight listed files match `.gitignore` patterns: `*.out` (2 × `preflight.out`) and `*.log` (6 logs).
  All eight are **force-added and committed**, so no ignored evidence is missing. This is the failure
  mode seen twice before in this project, and it does not recur here.
- The digests in the `PREFLIGHT.md` evidence table all recompute (see the table below).

## Findings

### BLOCKING
None.

### MAJOR
None.

### MINOR

- **MINOR-1: Parts of the resource receipt have no evidence.** `PREFLIGHT.md` §2 states 128 logical
  CPUs, 1,006 GiB RAM, `/ceph` 329 T free, `/tmp` 596 G free, and "the only `dwong` HTCondor job is the
  held Paper A probe `760193.0`". No committed capture contains any of these: the driver runs no
  `df`, `nproc`, `free` or `condor_q`, and a grep finds these values only in `PREFLIGHT.md`. The draft
  note asks the receipt to record "available storage". None of these values gates the launch, which
  needs a fresh admission. In future, capture them in the driver.
- **MINOR-2: The tmux claim contradicts the committed capture.** `PREFLIGHT.md` §4 says
  "`tmux_after.txt` records `SESSION_ABSENT`". Both `attempt-1/captures/tmux_after.txt` and
  `attempt-2/captures/tmux_after.txt` contain `SESSION_PRESENT`. This is most likely the tmux session
  that ran the driver, still alive while its own cleanup ran. The server is evidenced as stopped (port
  closed, card 0 at 0 MiB, lease free), so inertness holds, but the sentence is false. This review is
  the correction. Do not edit `PREFLIGHT.md` (see §2 item 2).
- **MINOR-3: No projection of the launch's GPU hold or wall clock.** The receipt restates the planning
  proposer-hours (18.7) and CPU-core-hours (36.2) but not the quantity that matters for Paper B
  priority. With `cpu.workers = 1` and serial manager calls, the server holds L40S card 0 on deepthought2
  for up to about 18.7 + 36.2 ≈ **54.9 h (about 2.3 days) before overhead**. The SIGTERM yield path
  (`request_yield` → `WindowClosed`) is the mitigation. The author's launch decision and Local's launch
  note should state this figure.

### NIT

- **NIT-1:** The GPU-time line counts only attempt-2 (about 10 s). Attempt-1 also held card 0, from
  00:13:21Z to 00:14:45Z (cold model load of 74 s; elapsed 84 s), for a total of about 94 GPU-seconds.
  Still negligible.
- **NIT-2:** "the dispatch admission receipt is the only file the window wrote" omits that the driver
  `mkdir -p`s the canonical parents (`/ceph/dwong/paperc_digits_e2_fork`, its
  `dispatch-20261205T0000Z-fork01/`, `/ceph/srv/dwong/paperb/paperc_digits_e2_fork`). The runner's
  `resolve(strict=True)` parent check requires them, and they are not attempt roots. The stale
  `admission.json` left at the dispatch path cannot pass at launch: the 10 s heartbeat and the
  watcher PID/start-tick/boot-id check reject it. The launch driver should `rm -f` it first, as this
  driver did.
- **NIT-3:** `RESULT.json` fields `no_attempt_roots` / `no_manager_call` / `no_worker_execution` and
  `identity.json` `paper_b_clear: true` are hard-coded by the driver, not measured. The real evidence
  is `attempt_roots_after.txt`, `server.log` and the watcher's own Paper B scan, all of which agree.
  The driver's `pgrep … || true` Paper B check does not gate; the watcher does.
- **NIT-4:** `watcher.log` is empty (0 bytes) in both attempts. The watcher logs nothing on success,
  so its state comes only from the admission JSON.

## Recomputed hashes (fresh clone at `fcdb2a85`)

| File | SHA-256 |
|---|---|
| `PREFLIGHT.md` (the digest the LAUNCH row must bind) | `7eba35287bd5d2fc090364fff237e57c80a757e7970a69bff08491f27d6e4031` |
| `docs/r1/proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json` | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| `fork_spec_ec2fb159.json` | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| `rendered_spec.json` | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| independent `--render` at `d5892031` (this review) | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| `run_fork_preflight.sh` | `66a7980f7ee8d97781025d7e77acede6f0f2a3de61c1f1b74093fddf23cbc8de` |
| `attempt-2/captures/RESULT.json` | `34341320ae96de31ad90eac0b561d192d36048ab808bcc6a3904629356c68f9b` |
| `attempt-2/captures/admission_ready.json` | `47ff68769ed1903ae8b861eb5ae1c9df3720c10a26ced4ef682d9d44b4cd8c01` |
| `attempt-2/captures/preflight.out` | `0ba8fdd4be23b36e0eddeb95562f15f698047a1009c6b70d8b8cedbe6a29696b` |
| `attempt-2/receipts/identity.json` | `db7d1543515896e04c3795a990c38be664fc9061c83ed00ef5f9ccb928e9d802` |
| `attempt-1/captures/preflight.out` | `dee1f2a2c72637be76068101f0c91ed4875a444a3ee5f5545fdd8f9c99f90b10` |
| `attempt-1/captures/admission_ready.json` | `e9ee2262b8f94049019844076b7f38187f53a0534dd60ad6c24c5dd4eee11045` |
| `docs/r1/reviews/PAPERC_DIGITS_E2_FORK_BINDING_REVIEW_20261205.md` (on `main`) | `a8e9ba63fb64be04e6cb9c1349066dda0ab6f6eb49919927f472f9280c97ee64` |
| `SHA256SUMS` check | 75/75 OK |

## Next

Merge the record as is. The coordinator should bind `PREFLIGHT.md` at `7eba3528…` in
`R1-PAPERC-E2-FORK-LAUNCH`. Local's launch note should carry the MINOR-3 figure (card 0 held for up to
about 55 h). Future drivers should capture storage, CPU/RAM and scheduler state (MINOR-1). Paper B
keeps priority: a fresh production admission window is required at launch.

FINAL VERDICT: ACCEPTED WITH MINORS @ fcdb2a85fb2bf97069b3f56c2fa2cc8c2f26c2d7
