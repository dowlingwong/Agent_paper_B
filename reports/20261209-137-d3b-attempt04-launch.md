# Compute 20261209-137 — D.3b attempt-04 launched from tag 08, waiting for an empty Ada card; Step5 still key-blocked

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-04 from tag 08) and
`compute/20261209-01` (Step5 blinded dev test; lower priority). Historical takeover card
`compute/20261126-00` has no pending action (kit c1 closed `166db0eb`; expansion G.1b sealed `cbc86fc5`).

**Base.** `origin/main` `c153e904c4af51d62a321a460ac2c1302f5a99ba`; queue
`origin/coord/coordinator` `8bc925168fef1cea7bcd957903ec7ed895ecabb3` ("attempt 04 cleared after
D1–D3"); report parent `origin/coord/compute` `b27f290c1` (report 136).

**Deliverable branch.** `origin/compute-20261209-d3b-attempt04-prep` @
`9999c30702d08c6877d228afcb76e13e287ae526` (D1 record fix on top of the accepted `ce34109d9`).

**Next action (Compute).** The detached waiter `a04-launch-wait` is polling for an empty RTX 6000
Ada. When one frees it creates the production session `d3b-prod-20261208-a-a04`, verifies the
preflight, prior-root seals 01–07, resume provenance and card admission, then runs chunk 08
(A5/`openml_credit_approval`). Report chunk 08 in report 138. Do not resubmit a04: the run root
now exists.

## Result (five lines)

- **Attempt-04 is launched and waiting for capacity, not running a chunk.** D1 (record fix),
  D2 (pre-accepted wrapper edit) and D3 (launch-directory check) are applied. The outer waiter
  `a04-launch-wait` (pane pid 1218797) started at 09:13:38Z and re-checks every 60 s; the
  production session `d3b-prod-20261208-a-a04` and chunk 08 do not exist yet.
- **All eight Ada RTX 6000 Ada cards are foreign-occupied** (`jzhan744`, 3.0–3.4 GiB each,
  95–96 % utilisation) at 09:13:39Z and 09:14:41Z. The launcher waits; there is no STOP and no
  wall-clock limit.
- **No chunk, campaign, GPU lease, paid call, label or outcome value** this round. Attempt-04
  held time is still 0; the cumulative sealed a01–a03 total remains **7.368906 h**.
- **D1: the record now verifies in a fresh clone.** The 14 `.log`/`.out` captures that
  `.gitignore` had excluded are force-added; `sha256sum -c --strict SHA256SUMS` gives **43/43 OK,
  rc 0** in a fresh clone of the branch tip.
- **Step5 remains unrun:** accepted tip `7d77b4de3`, but `STEP_API_KEY` is absent in the
  `deepthought` process at 09:10:56Z and 09:15Z. Zero paid requests.

## D1 — record captures (branch `compute-20261209-d3b-attempt04-prep`)

Commit `9999c3070` force-adds exactly the 14 manifest files ignored by `.gitignore`
(`*.log`, `*.out`): three each of `driver.log`, `launch.out`, `launcher-card-wait.log` and
`skip.out` under `captures/{valid-resume,missing-entry-resume,void-a02-resume}/`, plus
`captures/wait-all-busy.out` and `captures/wait-all-busy/launcher-card-wait.log`. The bytes came
from the preparation worktree and match the manifest, including
`captures/wait-all-busy/launcher-card-wait.log` sha256
`94b289f29b9e77fcbde8d52bde553c4951f6e7e24804b210045cb637d21b8655`.

Fresh-clone check: `git clone --no-local --branch compute-20261209-d3b-attempt04-prep` then
`sha256sum -c SHA256SUMS` in `docs/r1/reports/d3b_attempt04_prep_20261209` → **rc 0, 43/43 OK**.

## D2 — wrapper edit on Ada (pre-accepted)

Deleted exactly the 9-line `08)` case (old lines 395–403) from
`/data1/zli538/paperb_d3b_attempt04_prep_20261209/scripts/run_d3b_prod_20261208a.sh`; the old
bytes are preserved as `run_d3b_prod_20261208a.sh.preD2` (mode 755, sha256 `294f0e7b…`).
`diff -u` shows only those 9 deletions; `bash -n` is clean. **No** `auth/retry-ledger-08.json` is
installed (`auth/` holds only ledgers 01 and 02).

| File | SHA-256 | Mode |
|---|---|---|
| `run_d3b_prod_20261208a.sh` (D2, launched) | `f683133323e208363bb3aac635c09ba156a23edc6ab7099f9b6484205bbbb3ff` | 755 |
| `run_d3b_prod_20261208a.sh.preD2` (reviewed `294f0e7b`) | `294f0e7be185a3f050b6400b4b17511a50da0c54b40dab457b9bc6289e9767dd` | 755 |
| `start_supervisor.sh` | `f8f732811f013898a3c5347dc6bf93471fcb669bdfa1b26fc38b715e8a1ec0a8` | 755 |
| `expected_seals.json` (allowlist) | `e27ad07ef7a75419b5e8dd0d892938de98155ebcd64f5594a842bae63b98611c` | 644 |

## D3 — launch and first evidence

Pre-launch recon (09:12–09:13Z): tmux had only `perm` and `perm2`; neither
`d3b-prod-20261208-a-a04` nor the waiter existed; attempt-04 root was absent; `auth/` had no
tag-08 ledger; all eight cards had foreign compute PIDs.

First outer attempt at **09:13:27Z exited rc 78**: `start_supervisor.sh`'s
`tmux has-session -t d3b-prod-20261208-a-a04` prefix-matched the outer session name
`d3b-prod-20261208-a-a04-wait`. No run root, session or job was created. Relaunched at
**09:13:38Z** with the outer name `a04-launch-wait` (no prefix collision), same inner command:

```
cd /data1/zli538/paperb_d3b_attempt04_prep_20261209/scripts
D3B_SESSION=d3b-prod-20261208-a-a04 \
D3B_PRIOR_ROOT=/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-03 \
D3B_PRIOR_HELD=7.368906 \
bash start_supervisor.sh any any \
  /data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04 a04 08
```

- Outer tmux: `a04-launch-wait`, pane pid **1218797**, console
  `/data1/zli538/paperb_d3b_attempt04_prep_20261209/launch-a04-console.log` (wrapper sha
  `f6831333…` recorded at start).
- Run root created 09:13Z with `logs/`, `status/`, `chunks/`, `cache/torch`;
  `logs/launcher-card-wait.log` records `card_select_start wait_seconds=60` and a
  `no_empty_card … sleeping 60s` line at 09:13:39Z and 09:14:41Z.
- Production session and `chunks/08-*` are absent; no `supervisor_env.sh` or
  `launch-env-names.txt` yet (they are written only after a card is admitted). When they appear,
  `launch-env-names.txt` must show `wrapper_sha256=f6831333…`, `prior_root=…attempt-03`,
  `prior_held=7.368906`, `start_tag=08`, `card_mode=auto`.
- Expected later in `driver.log`: preflight PASS, `resume_provenance … prior_held=7.368906
  start_tag=08`, seven `chunk_skip_sealed … source=prior_root` lines with seals
  fc41de33/f0767987/18fd9a78/5addb46c/5153ea54/f83b111f/febd39fb, `card_admitted` on the chosen
  UUID, and **no** tag-08 `retry_ledger_install`.

## Review verdict

Attempt-04 prep **ACCEPTED WITH CONDITIONS** by
`review-20261209-d3b-attempt04-claude` @ `b79f5520` (conditions D1–D3 at `ce34109d9`); the
coordinator cleared the launch after D1–D3 (`8bc925168`). D1–D3 are applied as written. No
independent review is claimed for this operational launch; the D2 wrapper diff is exactly the
pre-accepted 9-line removal.

## Tests

- D1: fresh-clone `sha256sum -c --strict SHA256SUMS` → rc 0, 43/43 OK.
- D2: `diff -u` exactly the 9-line `08)` deletion; `bash -n run_d3b_prod_20261208a.sh` → OK;
  `stat` modes checked; `expected_seals.json` parses and hashes to `e27ad07e…`.
- No `r1/tests` run: this round changes a record manifest and a host launch wrapper only (the
  wrapper edit is pre-accepted); no Python or campaign code changed.

## What happens next

1. Waiter admits the first empty RTX 6000 Ada, creates `d3b-prod-20261208-a-a04`, and the wrapper
   checks preflight, the seven prior seals, provenance and card isolation. Chunk 08 is
   A5/`openml_credit_approval`, expected about 1 h.
2. Report chunk 08 with per-campaign worker success counts, wall, held device-h (starting at
   7.368906 h), calls, tokens, rule/value skips, A5 forecast/`prior_unavailable` fractions,
   worker-cap vs 80-call-cap endings, and the §10 failure classification and pooled rate.
   Continue chunks 09–14 under the existing halt rules.
3. After all 14 seals: build/review the §10 stage-admission receipt, then run the terminal audit
   at `052aa576` on `deepthought`.
4. Step5: re-check `STEP_API_KEY` each round; when present, run the reviewed audit → estimate →
   smoke → infer → freeze → score sequence at `7d77b4de`, never taking D.3b/audit capacity.

## Idle, running elsewhere and blocked

- **Running here:** `a04-launch-wait` (outer waiter, pane pid 1218797) polling every 60 s.
- **Running elsewhere:** eight foreign `jzhan744` compute processes on Ada cards 0–7 (never
  touched); Paper A's HTCondor `760328.0` (TOpAS `c03-001-110`, 1 CPU, 0 GPU) is not a Paper B job.
- **Idle:** `deepthought` (audit checkout pre-staged), TASL-2, TASL-7. No HTCondor job from this
  round.
- **Blocked:** chunk 08 on an empty Ada card (waiter handles it); chunks 09–14 on each preceding
  seal; terminal audit on all 14 seals and the reviewed admission receipt; Step5 on
  `STEP_API_KEY`.
- **Next round should check:** (a) whether `d3b-prod-20261208-a-a04` exists and the waiter log
  shows `card_selected`; (b) chunk 08's seal and `driver.log` provenance lines; (c) the
  `STEP_API_KEY` boolean on `deepthought`; (d) **do not resubmit a04** — the run root and waiter
  already exist; if the waiter is gone without a production session, reconcile before relaunch.

## Decided alone

Named the outer waiter `a04-launch-wait` after the prefix collision, keeping the inner production
name and launch command exactly as the card specifies. Kept the reviewed `294f0e7b` wrapper as
`.preD2` rather than overwriting it, and did not install the tag-08 ledger (D2). Did not wait
inside the round for a card, did not touch any foreign process, and did not read a label or
outcome value.
