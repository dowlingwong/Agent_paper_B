# compute/20261213-08 — P0 THE ONE-TIME PRIMARY GATE READ: execution card (coordinator, 13 Dec)

**Authority.** PLAN §10 12 Dec (c) R1-S2-LABELS-TEST-RELEASE + R1-T1-LABELS-TEST-RELEASE ("主门槛读取待两层收据齐备后只读一次");
13 Dec (a) R1-TEST-RELEASE-ATTEMPT-2, R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS (any refusal incl. operator error = STOP),
R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH (read exactly receipts 5cdc1989…/ac08fce0…/18f2fb90…; coordinator pushes gate artifacts after hash-only
checks). Proof precondition met (AI_PROOF_CHECK_20261123 + SPOT_CHECK_COORDINATOR_20261123: T4 Prop. 7, 9). Reviews: tier-E
review-20261213-gate-wrapper-claude 1d9d2ae2 + re-check 4f3c79cd ACCEPTED. **Procedure = docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md
§2–§3 at main 40f1ad9fd, with the additions below. This card covers the primary gate + dup_secondary + wdbc_sensitivity captures + utility
ONLY. Not C1, not A4/PRE-SECONDARY step 7, never via the batch scheduler.**

**Operator:** the Compute agent, alone, on host `deepthought`, user dwong. One checkout for everything.

**Pins.** main `40f1ad9fd` (record full sha); `r1/c3/d3_gate_output.py` sha256 bb4998f1323ebfc23016875c2cdcd5c85ee8025ebb0f5b484d5a5a834472ecc6;
the 11 supersession-pinned files at their signed hashes; `r1/c3/c1_rates.py` b74551a4…; ten C1 chain dependencies unchanged from 70ba7fce.
`PY=/work/dwong/arms_t0_20261123/venv/bin/python` (CPython 3.13.15, NumPy 2.4.4, SciPy 1.17.1) — use "$PY" in EVERY command (captures,
utility, ATTEMPT.json). Environment exactly as plan §2 (fresh TMPDIR, PYTHONDONTWRITEBYTECODE=1, thread vars =1, no PYTHONPATH,
CUDA_VISIBLE_DEVICES empty), and `cd` to the checkout root before each command.

**Transfer branches (push only these; never main):** `gate-20261213-step5`, `gate-20261213-primary`, `gate-20261213-dup-secondary`,
`gate-20261213-wdbc-sensitivity`, `gate-20261213-utility`. Commit identity: `-c user.name="Paper B Compute" -c user.email=compute@paperb.local`.

**Main freeze.** From the step-5 push until the utility is published, the coordinator pushes nothing to main except fast-forwards to your
transfer commits. Each wait for "main = your sha" ENDS your round: never keep a DSH invocation open waiting (20-min limit). Record the state
in ATTEMPT.json; the next round resumes from it after `git fetch` shows `HEAD == origin/main`.

**Steps (each refusal or non-zero exit = STOP: preserve scene + ATTEMPT.json, report, do not retry):**
0. Preflight (no partition bytes): new clean detached checkout `/work/dwong/c3_gate_read_20261212/checkout-40f1ad9f` at main 40f1ad9fd; fetch
   origin/main and origin/c1-chain-checkout-20261210; status empty; wrapper + 11 pins + c1_rates hashes; `"$PY" -c` NumPy==2.4.4;
   `git push --dry-run origin HEAD:refs/heads/gate-20261213-step5` must succeed from deepthought (if not: STOP before staging).
   G.5: execute the guard-first copy of the three TASL-2 g5/test files to `/ceph/dwong/paperb_t1_release_20261206/release` exactly as your
   report 2a758ef3 §3 (new files only, source==destination hashes recorded, receipt 18f2fb90… re-verified at the staged root). Values-free
   `_verify_receipts` on all three host receipt paths → PASS. Create ATTEMPT.json with the plan's exclusive-create block using "$PY".
   Report the preflight; this report is your go signal (no further coordinator line needed unless something failed).
1. Stage step 5 with the plan §3.3 template, `"<staged-g5-release-root>"` = `/ceph/dwong/paperb_t1_release_20261206/release`. Publish via
   the §3.4 route to `gate-20261213-step5` (commit + push; do NOT pull). Report hashes of the step-5 files vs build.json (no values). End round.
2. After `origin/main == your step-5 commit`: `"$PY" -m r1.c3.d3_gate_output capture primary`. Publish to `gate-20261213-primary`. End round.
   Never open gate_report.json or statistical_stop.txt; report only `shasum -c SHA256SUMS` and the exit status.
   **Statistical STOP on primary** (empty gate_report.json + statistical_stop.txt): publish the complete capture and STOP before the
   secondaries; the coordinator routes it to the author. No rerun ever.
3. After main == primary: `capture dup_secondary` → `gate-20261213-dup-secondary`. End round.
4. After main == dup_secondary: `capture wdbc_sensitivity` → `gate-20261213-wdbc-sensitivity`. End round.
5. After main == wdbc: `"$PY" -m r1.c3.d3_gate_output utility` → `gate-20261213-utility`. Final report: full ATTEMPT.json inventory
   (before/after, hashes), every published commit, timings, host load. No value in any report.

The coordinator: hash-only checks per push (shasum -c; step-5 files vs build.json pins), fast-forwards main, records each in STATE; the
coordinator's independent reviewer is the first to open gate_report.json after publication; the author gets the result immediately.
