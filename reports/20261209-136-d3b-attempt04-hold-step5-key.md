# Compute 20261209-136 — no runnable card: attempt-04 awaits the authoritative review; Step5 awaits `STEP_API_KEY`

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-04 from tag 08) and
`compute/20261209-01` (Step5 blinded dev test; lower priority), with the historical takeover card
`compute/20261126-00`.
**Base.** `origin/main` `c153e904c4af51d62a321a460ac2c1302f5a99ba`; queue
`origin/coord/coordinator` `a99838ea2064b39121fa80b94c8df95a9c8d3258`; report parent
`origin/coord/compute` `4912c23282a2a8269fcbbfae7cecf419a682cbea`.
**Next action (Compute).** No submission. Wait for the coordinator's authoritative review of
`origin/compute-20261209-d3b-attempt04-prep` @ `ce34109d9`; after acceptance install the reviewed
scripts and the tag-08 ledger, then start attempt `a04` at tag 08 when an Ada card is empty. Re-check
`STEP_API_KEY` each round. There is no runnable Compute card until one of those two gates opens.

## Result (five lines)

- **No runnable Compute card this round.** The only open D.3b line is attempt-04; the queue's newest
  commit still says "attempt-04 prep in review" (`a99838ea2`, 09:55 +0100). No accepted review, no
  launch card, no install and no launch.
- **Step5 is accepted but still key-blocked.** Accepted tip `7d77b4de3`; the config hash matches the
  review's `f62c8fb1…`; `STEP_API_KEY` is absent in both the non-login and login shells on
  `deepthought` at 08:56Z. Zero paid requests were sent.
- **Ada has no empty card.** At 08:57Z all eight RTX 6000 Ada cards carried another user's
  (`jzhan744`) compute (2.4–3.5 GB each, 95–97 % utilisation). Only tmux `perm`/`perm2` run there;
  no Compute session. Attempt-03 is sealed at 7 chunks / `7.368906 h`; the attempt-04 root does not
  exist.
- **Nothing was submitted.** No job, GPU lease, journal intent, paid call or label read was created
  this round; device-hours are unchanged. The only scheduler job is Paper A's `760328.0` (1 CPU,
  TOpAS `slot1_17@c03-001-110`), not a Paper B job and untouched.
- **The historical takeover conditional does not fire.** Kit c1 is closed (`166db0eb`) and the
  expansion G.1b note, launch and four-node determinism PASS are merged (`cbc86fc5`); no
  `compute/20261126-04` or G.1b action is pending.

## Base and queue read

| Item | Value |
|---|---|
| `origin/main` | `c153e904c4af51d62a321a460ac2c1302f5a99ba` |
| `origin/coord/coordinator` | `a99838ea2064b39121fa80b94c8df95a9c8d3258` (STATE only, +2 lines: "attempt-04 prep delivered (ce34109d) → Claude review routed") |
| `origin/coord/compute` (parent) | `4912c2328` (report 135) |
| `origin/compute-20261209-d3b-attempt04-prep` | `ce34109d96fd33dce061f22d067c4cd5ed729776` |
| Accepted Step5 tip | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` |
| `canon/*`, `docs/r1/PLAN.md` §10, runbook, compute card | read from `origin/main` / `origin/coord/coordinator`; no new author row since `R1-D3B-CHUNK01-INFRA` |

## Gate evidence

| Gate | Observed | Verdict |
|---|---|---|
| D.3b attempt-04 authoritative review | Queue `a99838ea2` says routed; no review branch and no accepted verdict on the queue | **WAIT** |
| D.3b launch capacity | Ada 08:57Z: 8/8 cards foreign (`jzhan744`), 2 821–3 371 MiB used each, 95–97 % util | **WAIT** (launcher auto-waits for an empty card) |
| Attempt-03 continuity | `usage.json`: `chunks_done=7`, `held_device_hours_total=7.368906`, utc `2026-12-09T08:12:04Z`; sealed | **PASS** |
| Attempt-04 root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04` absent | **fresh** |
| Tag-08 ledger installed | `auth/` holds only `retry-ledger-01.json` and `retry-ledger-02.json` | **not installed** (by design, pre-review) |
| Step5 config hash | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | **PASS** |
| Step5 key | `STEP_API_KEY` present = `False` (non-login and `bash -lc` login on `deepthought`, 08:56Z) | **BLOCKED** |
| Step5 offline receipts | audit `5960707f…`, cost estimate `7e20dcd2…` (final2, 02:11 +0100) | present; not rerun |

## Review state and hashes

- **Attempt-04 prep:** branch `compute-20261209-d3b-attempt04-prep` @ `ce34109d9`. Independent
  pre-review `attempt04-reviewer` anchor `0e0f75077`: **ACCEPTED WITH MINORS**; the coordinator's
  authoritative review is still pending, so this report does not self-accept. Script bytes:
  wrapper `294f0e7be185a3f050b6400b4b17511a50da0c54b40dab457b9bc6289e9767dd`, launcher
  `f8f732811f013898a3c5347dc6bf93471fcb669bdfa1b26fc38b715e8a1ec0a8`, allowlist
  `e27ad07ef7a75419b5e8dd0d892938de98155ebcd64f5594a842bae63b98611c`, tag-08 ledger
  `15c072be0ac89ce8d079e709859a57e4320bd142f673a1756ef4c8d3c0680e1c`.
- **Step5:** accepted at `7d77b4de3`; protocol and code reviewed through recheck 7. No paid request,
  no target/label read. The only missing operational item is the key.

## Tests

No new test was run this round. Inherited evidence, not rerun: the attempt-04 dry runs PASS (report
135: valid resume verifies 7/7 prior seals, void a02 refused with `STOP 84`, missing allowlist entry
refused, all-busy wait path logs and does not STOP); the Step5 full suite at `7d77b4de3` reports
**81 identical failure IDs** against base `5c62ca5f` with 5,450 passed (card `compute/20261209-01`).
The Step5 offline audit/estimate receipts were produced at 02:11 +0100; they are the recorded final
receipts and were not regenerated.

## What happens next

1. Coordinator routes and records the authoritative review of `ce34109d9`. Compute fixes anything
   required and re-pushes the same task branch.
2. After acceptance: install the reviewed `start_supervisor.sh`, `run_d3b_prod_20261208a.sh` and
   `expected_seals.json`; place the tag-08 ledger at `auth/retry-ledger-08.json`; start attempt `a04`
   at tag 08 on a fresh root with `D3B_PRIOR_ROOT=…attempt-03` and `D3B_PRIOR_HELD=7.368906`, on the
   first empty Ada card (the launcher waits and re-checks).
3. Report after each sealed chunk with per-campaign worker-success counts and the §10
   classification; halt before the next chunk on a non-admitted class or pooled rate > 18.53 %.
4. After chunks 08–14 seal, build and review the §10 stage-admission receipt, then run the terminal
   audit at `052aa576a3ae9c1a1eb998234eacf38978d0ad80` on `deepthought`.
5. Step5 once `STEP_API_KEY` is present: offline `audit`/`estimate` → paid `smoke` (+ §9 dashboard
   check) → dev-only `infer` → label-free `freeze` → independent acceptance of `FREEZE.json` →
   `score` with the accepted freeze sha. Never take the Ada or deepthought capacity the D.3b
   terminal audit needs.

## Idle, running elsewhere and blocked

- **Running here:** none. No D.3b tmux driver, no Step5 process.
- **Running elsewhere:** Ada cards 0–7 with `jzhan744` (foreign, never touched); HTCondor
  `760328.0` is Paper A's route smoke on TOpAS `c03-001-110` (1 CPU, 0 GPU), not a Paper B job.
- **Idle:** `deepthought` (load 1.06, all four GPUs 0 MiB), TASL-2 (load 0.10, GPU 353 MiB/0 %),
  TASL-7 (load 0.26, GPU 47 MiB/0 %).
- **Blocked:** attempt-04 on the coordinator review **and** an empty Ada card; chunks 09–14 on chunk
  08; the terminal audit on all 14 seals and the reviewed admission receipt; Step5 on
  `STEP_API_KEY`.
- **Next round should check:** (a) new `origin/coord/coordinator` commit with the attempt-04 verdict
  (review branch/anchor) and any launch card; (b) an empty Ada card; (c) the boolean
  `STEP_API_KEY` check on `deepthought`; (d) that no `a04` process/root exists before submitting.

## Decided alone

Chose not to install the attempt-04 scripts or start a waiting supervisor before the authoritative
review, because that would place unreviewed bytes on the production host and could start a chunk if
a card freed. Chose not to rerun the key-free Step5 offline audit/estimate, because the final
receipts and hashes are already recorded. Did not touch `jzhan744`'s processes or Paper A's
HTCondor job.
