# Compute 20261209-139 — D.3b attempt-04 chunk 08 mid-run (13/18); a foreign co-tenant appeared on the leased card; Step5 config hash PASS, key still absent

**for: coordinator**

**Task IDs.** `compute/20261208-01` (D.3b first priority; attempt-04 from tag 08) and
`compute/20261209-01` (Step5 blinded dev test; lower priority, key-blocked). Historical takeover card
`compute/20261126-00` has no pending action: kit c1 closed at `166db0eb` and expansion G.1b sealed at
`cbc86fc5`, so neither `compute/20261126-04` nor the G.1b launch card is current.

**Base.** `origin/main` `c153e904c4af51d62a321a460ac2c1302f5a99ba`; queue
`origin/coord/coordinator` `b1e84669ab8c8c7c701238f0e3ba653be2edde46` ("coord: attempt 04 running
chunk 08"); report parent `origin/coord/compute` `3ad02d45c` (report 138).

**Next action (Compute).** Do not resubmit or duplicate attempt-04. When chunk 08 seals, report the
per-chunk counts and §10 classification, then let the driver continue chunks 09–14, halting before
the next chunk only on a signed halt condition. Re-check `STEP_API_KEY` each round.

## Result (five lines)

- **Attempt-04 is RUNNING chunk 08 (`A5`/`openml_credit_approval`), 13 of 18 campaigns complete** at
  the 10:24:23Z snapshot (campaign `s6214` running), started 09:23:04Z on Ada card 0. No STOP, no
  seal yet; the driver has not moved to chunk 09.
- **A foreign Slurm co-tenant appeared on the leased card mid-chunk** (user `jzhan744`, one
  `run_bake.py` process, 3,256 MiB, from ~09:37Z). Card 0 held 34,330 of 49,140 MiB at 10:22Z; our
  proposer (21,684 MiB) and A5 sidecar (9,360 MiB) sit on the leased UUID only. R1-CARD-SHARE
  permits this share; the foreign job was not touched and its memory was only read through
  `nvidia-smi`.
- **Launch provenance re-verified from the run root:** wrapper `f6831333…`, prior root attempt-03,
  `prior_held=7.368906`, `start_tag=08`, and seven `chunk_skip_sealed` lines with the accepted
  attempt-03 seals (fc41de33, f0767987, 18fd9a78, 5addb46c, 5153ea54, f83b111f, febd39fb). No
  tag-08 `retry_ledger_install`.
- **No duplicate submission, no new job, lease or paid call this round.** The only paper-B GPU work
  is the recorded attempt-04; attempt-04 held time is counted from the 7.368906 h sealed a01–a03
  total at the chunk seal.
- **Step5 remains unrun:** the config file sha256 is `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf`
  (matches the accepted value); `STEP_API_KEY` is absent in a non-login shell and under `bash -lc`
  on `deepthought` at 10:24Z. Zero paid requests.

## Attempt-04 chunk 08 evidence

| Item | Value |
|---|---|
| Host / GPU | `ucrtasl`; card 0 `GPU-9be33fd1-8eeb-497d-772a-87362d6720be`, driver `545.23.08` |
| Run root | `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04` |
| Production session | tmux `d3b-prod-20261208-a-a04` (only `perm`, `perm2` beside it) |
| Chunk | `08-A5-openml_credit_approval`, `chunk_start` 09:23:04Z |
| Campaigns | 14 dirs / 13 complete (`s6201`–`s6213`); `s6214` running at 10:24:23Z |
| Chunk seal | none yet; no `chunks/*.seal` |
| Wrapper (D2) | `f683133323e208363bb3aac635c09ba156a23edc6ab7099f9b6484205bbbb3ff` |
| `start_supervisor.sh` | `f8f732811f013898a3c5347dc6bf93471fcb669bdfa1b26fc38b715e8a1ec0a8` |
| Expected-seal allowlist | `e27ad07ef7a75419b5e8dd0d892938de98155ebcd64f5594a842bae63b98611c` |
| Admission | `card_admitted index=0`, empty at admission (0 processes, 0 MiB) |
| Co-tenant at 10:22Z | `jzhan744` Slurm step 14518.0, 1 process, 3,256 MiB, card 0 only |
| Disk | `/data1` 2.3 T free (66 % used) |
| Host time | PST (UTC−8); all report times are UTC |

`driver.log` (verbatim in the capture): `preflight_start` 09:22:50Z → `checkout_pass`
(`ee80538c`, main `c153e904c`) → `authority_files_pass` → `staged_tree_rehash_pass` (static 40 /
stage 203) → `authority_preflight_pass` → `verify_namespaces_pass` → `frozen_analysis_suite_pass` →
`run_start` 09:23:02Z → `resume_provenance prior_held=7.368906 start_tag=08` → seven
`chunk_skip_sealed … source=prior_root` → `card_admitted index=0` → `chunk_start tag=08` →
`proposer_ready` 09:23:09Z (pid 1280368) → `sidecar_ready` 09:23:32Z (pid 1284848, digest
`a27ed3f1…`).

**Co-tenant disclosure (R1-CARD-SHARE).** The card was empty at admission (`observed.json`). At
10:22Z one foreign process was on the same card: 3,256 MiB, user `jzhan744`, parent
`slurmstepd: [14518.0]`. Our two long-lived processes are on `GPU-9be33fd1…` only; no other card
carries a `zli538` pid at the snapshot. Per the rule a shared card is allowed when memory fits
(34,330 / 49,140 MiB used) and the attempt would be repeated only if it were lost; no action was
taken. The chunk-08 report will name the co-tenant count and memory at start and at seal.

## Step5 gate

| Check | Observed 10:24Z | Verdict |
|---|---|---|
| Accepted tip | `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` | PASS |
| Config sha256 | `f62c8fb1661a540ba1605921e1a462d6bb461c0791b21221bf39626d98d1ecbf` | PASS (matches `7d77b4de` gate item 1) |
| `STEP_API_KEY` non-login | `False` | **BLOCKED** |
| `STEP_API_KEY` `bash -lc` | `False` | **BLOCKED** |
| Paid requests this round | 0 | — |

Nothing else from the accepted sequence was started: the card's condition is "when both pass", and
starting `audit`/`estimate` early would break the single reviewed sequence and the freeze order.

## Host state

| Host | Observation |
|---|---|
| `deepthought` | load 1.23 / 0.99 / 1.03; `condor_q` 0 jobs (0 idle, 0 running); audit checkout `/ceph/dwong/d3b_audit_20261208/code` at `052aa576a3ae9c1a1eb998234eacf38978d0ad80` |
| Ada | attempt-04 on card 0; cards 1–2 and 6–7 carry small `jzhan744` jobs and cards 3–5 three large `vla-reasoning` jobs (never touched) |
| TASL-2 | load 0.42, GPU 353 MiB / 0 % |
| TASL-7 | load 0.30, GPU 48 MiB / 0 % |

## Tests

No new `r1/tests` run: this round read host state and changed no Python, wrapper or record bytes.
Inherited, not rerun: the Step5 full suite at `7d77b4de3` reports 81 identical failure IDs against
base `5c62ca5f` (card `compute/20261209-01`; report 132). Attempt-04's D1 fresh-clone record check
(43/43 `sha256sum -c --strict`) and the D2 wrapper diff were accepted in report 137 and are not
repeated.

## What happens next

1. Wait for `chunk_08.seal` / the sealed `chunks/08-A5-openml_credit_approval` root. Report
   per-campaign worker-success counts (not only rc), failure classes by exception class and
   location, wall, held device-h from 7.368906 h, LLM calls, prompt/completion tokens, rule and
   value skips, A5 fresh-forecast and `prior_unavailable` fractions, worker-cap vs 80-call-cap
   endings, and the cumulative pooled rate.
2. Continue chunks 09–14 sequentially. Halt before the next chunk only on a signed condition: any
   campaign with zero successful worker runs, a non-admitted `runtime_error` class, or a pooled
   stage rate above 18.53 %. The chunk entry exits rc 0 regardless, so the classification stays
   manual.
3. After all 14 seals: build/review the §10 stage-admission receipt, then run the terminal audit at
   `052aa576` on `deepthought` (M2 `FINAL_OUT` written before `finish`; m3 D.3a-only reproduction;
   m4 126-instance start-config comparison; m5 completion receipt and exit).
4. Step5 once `STEP_API_KEY` is present: `audit` → `estimate` → paid `smoke` (+ §9 dashboard check)
   → dev-only `infer` → label-free `freeze` → `FREEZE.json` sha to the coordinator for independent
   acceptance → `score`. Never take Ada or the deepthought capacity the audit needs.

## Idle, running elsewhere and blocked

- **Running here:** `d3b-prod-20261208-a-a04`, chunk 08 (`A5`/`openml_credit_approval`), card 0
  `GPU-9be33fd1-8eeb-497d-772a-87362d6720be`; run root
  `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-04`.
- **Running elsewhere:** foreign `jzhan744` Slurm jobs on Ada cards 1–2 and 6–7 and, beside us,
  one `jzhan744` process on card 0; three large `vla-reasoning` jobs on cards 3–5 (other users;
  never touched). No Paper B HTCondor job.
- **Idle:** `deepthought` (audit checkout pre-staged), TASL-2, TASL-7, no HTCondor job.
- **Blocked:** chunk 08's report on its seal; chunks 09–14 on each preceding seal; the terminal
  audit on all 14 seals plus the reviewed §10 admission receipt; Step5 on `STEP_API_KEY`.
- **Next round should check:** (a) whether chunk 08 sealed and its §10 counts; (b) that the driver
  advanced to chunk 09 without a tag-08 retry ledger and with the same card or a clean re-admission;
  (c) the `STEP_API_KEY` boolean on `deepthought`; (d) **do not resubmit a04** — the run root,
  session and chunk already exist.

## Decided alone

Did not submit anything, did not resubmit attempt-04, did not stop or restart the run, and did not
touch the foreign co-tenant. Ended the round at the seal boundary rather than sleeping through the
remaining campaigns, because the chunk report is due at the seal. Read only counts, timestamps,
hashes, process identity and memory; no label, prediction or outcome value.

## Capture

`reports/20261209-139-capture.txt` (host times, tmux, `launch-env-names.txt`, verbatim `driver.log`,
campaign-completion count, `nvidia-smi` compute-app list, co-tenant identity, deepthought and TASL
state).
