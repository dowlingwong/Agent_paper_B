# D.3b stage-admission receipt: independent admission review (C1, C2, C5; Claude, tier E)

**Reviewed.** `compute-20261209-d3b-admission-b` @ `877fa9a2cb97cb918a03fd53639642fa1e261dbf`
(`docs/r1/reports/d3b_admission_20261209/`):

| File | SHA-256 |
| --- | --- |
| `ADMISSION.json` | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| `COMPLETION.json` | `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` |
| `classify_d3b_charged_runs.py` | `b0ab7db2ed51c0ea95a52a9a42ca609d90d33bbac495a60a3c20d8fa536be646` |

I also used report 155 and the per-chunk reports 125–154 on `coord/compute`. The builder
review is `review-20261209-d3b-admission-claude` @ `956fdfa9` (conditions C1–C6).
**Method.** Fresh clone, committed bytes only. I have no production data. The 14
classification captures (`classification-NN.json`) and the sealed run records are **only on
Ada** (`/data1/zli538/paperb_d3b_admission_20261209/completion-20261209T2050Z/` and the
production tree), so I could not open them. Every check that needs those bytes is written
below as an exact read-only host command, with the output it must print. I read no metric,
label or outcome value.

## What I verified from committed bytes

**Receipt consistency (all 14 chunks pass).** For every tag:
- the classes partition the charged runs: `successes + invalid_config + other + |runtime_errors| = charged_runs`;
- `ADMISSION.worker_failures` equals `charged_runs − successes`;
- the admission `seal_sha256` equals the completion seal;
- `evidence_sha256` equals `captures[tag].sha256`;
- `chunk_exit` is 0;
- for tags 01–08, the seal equals the allowlist `a065e22f…`, which I re-hashed from the
  attempt-05 prep branch.

| Tag | Arm/node | Charged | Successes | invalid_config | Other | Runtime (admitted) | Pre-exec |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: |
| 01 | A3 digits_mlp | 360 | 360 | 0 | 0 | — | 0 |
| 02 | A5 digits_mlp | 359 | 359 | 0 | 0 | — | 0 |
| 03 | A3 openml_breast_w | 360 | 260 | 99 | 0 | ParserError `s6202-trial-012` | 12 |
| 04 | A5 openml_breast_w | 360 | 264 | 96 | 0 | — | 19 |
| 05 | A3 openml_climate | 350 | 292 | 58 | 0 | — | 4 |
| 06 | A5 openml_climate | 358 | 297 | 60 | 0 | ParserError `s6210-trial-020` | 1 |
| 07 | A3 openml_credit_approval | 360 | 284 | 75 | 0 | ParserError `s6202-trial-011` | 6 |
| 08 | A5 openml_credit_approval | 360 | 288 | 71 | 0 | ParserError `s6202-trial-011` | 6 |
| 09 | A3 openml_ionosphere | 360 | 304 | 56 | 0 | — | 10 |
| 10 | A5 openml_ionosphere | 360 | 313 | 46 | 0 | ParserError `s6206-trial-018` | 5 |
| 11 | A3 openml_sonar | 360 | 310 | 50 | 0 | — | 6 |
| 12 | A5 openml_sonar | 360 | 303 | 56 | 0 | ParserError `s6201-trial-020` | 8 |
| 13 | A3 tabular_mlp | 354 | 354 | 0 | 0 | — | 0 |
| 14 | A5 tabular_mlp | 351 | 351 | 0 | 0 | — | 6 |

- **Totals.** Charged 5,012; successes 4,339; invalid_config 667; other 0; admitted runtime
  errors 6; pre-execution 83. Failures are 673/5,012 = **13.4278 %**, and
  `10000·673 ≤ 1853·5012` holds. This matches the stated pool.
- **Agreement with the reports.** The running pooled rates in the per-chunk reports
  re-derive exactly from these rows: 254/1,789 after 05, 315/2,147 after 06, 391/2,507
  after 07, 463/2,867 after 08, 519/3,227 = 16.083 % after 09. Each incident tag (03, 06,
  07, 08, 10, 12) matches its chunk report. Tags 13–14 carry no incident, and report 154
  confirms tag 13 has no failure of any class.
- **Seals 09–14.** They match the chunk reports: 144 (`19d2fb6d`), 146 (`dc2f5706`), 148
  (`28c22029`), 150 (`8ee5b913`), 154 (`7ed2af8f`), 155 (`dc3ea465`).
- **Worker successes, not rc.** Every chunk has successes > 0 and well above zero per
  chunk (minimum 260/360). This rules out a repeat of the a02 PATH failure, where every
  run in a chunk failed.
- **The admission file.** It has the schema of the accepted builder:
  - constants: paper `ee80538c`, note `3410b8dd`, manifest `e3a6db2b`;
  - `driver_exit` is the integer 0, and `section_10_verdict` is `PASS`;
  - `completion_receipt_sha256 = 922f5ae7…` equals the completion file;
  - it has 14 rows named `<ARM>__<node>__r0`.
- **C5, builder provenance.** `r1/c3/d3/d3b_admission_receipt.py` at
  `2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9` hashes to `3dbc2309…`, the accepted builder.
  The commit is not on main yet; C5 allows running from that commit. The README records
  the detached checkout, the exact command, exit 0 and empty stderr. **C5 is met.**

## Review of `classify_d3b_charged_runs.py`

**Correct and fail-closed.**
- **Identity, ownership and seals.** Root and attempt mapping (a03 01–07, a04 08,
  a05 09–14), and `chunk_roots` identity, state and `run_root` equality. Allowlist
  equality for 01–08 against the pinned allowlist sha. The raw `SHA256SUMS` digest is
  checked, then `sha256sum -c --strict` is run.
- **Run markers.** a05 `DONE`/`RUN_ID`, no `STOP.json`, and every chunk's
  `status/<tag>-status.json` rc 0.
- **Chunk record.** Schema, `complete`, `W=20`, `llm_cap=80`, exact 18 instances.
- **Per-campaign caps.** `worker_runs ≤ 20` and `llm_calls ≤ 80`, `ended_on` in the
  signed set.
- **Charged runs.** Totals per campaign and per chunk must equal the signed summary
  (`recorder.count`). Control-plane skips and `local_worker_precheck` rows are excluded,
  which the summary agreement confirms.
- **Stage gates.** The integer pooled gate, the A5 fallback ≤ 1 %, `budget_hit = oom = 0`,
  parse ≤ 20 % and thinking ≤ 1 %. One GPU model and one chunk-manifest hash.
- **Output.** Captures are written outside the tree to a fresh directory.

**Gaps against C1/C2** (none of them changes a number in the receipt, but each has to be
closed on the host):
- **g1. `invalid_config` is taken from the worker's tag.** Only `runtime_error` rows are
  re-classified from the log (`FAILURE_MESSAGE`). C1 requires classification "by exception
  class + location, not the worker's own tag" for **every** failure. A non-admitted runtime
  error tagged `invalid_config` would pass unseen. The per-chunk reports say the
  `invalid_config` rows were inspected ("proposal-induced value validation, no traceback"),
  but the script does not do it. → K2.
- **g2. The ParserError match checks the text, not the location.** It tests
  `ParserError:` plus "while parsing a flow mapping", and not where the parse was raised.
  This is acceptable for the signed class "YAML `ParserError` from a truncated mapping
  value", but K2 prints the location anyway.
- **g3. Payload key names are assumed.** The LLM checks assume `payload.parse_failed` and
  `payload.reasoning_tokens`. If either name is wrong, the count is silently 0. Using
  `reasoning_tokens` presence as the thinking signal follows the repository's convention
  (`completion_tokens_details.reasoning_tokens`, as in `stage_a.py` and the fake server).
  But absent and zero cannot be told apart, and the proposer route is pinned
  thinking-off. → K3.
- **g4. The fallback mirror omits a consistency check.** The A5 mirror leaves out the
  signed `fallback_stop` check that `prior_unavailable` events match the failed forecasts.
  → K4 runs the signed function.
- **g5. `driver_exit` is not derived.** It is a constant 0 and is never derived from the
  `run_done` line. Infra attempts per chunk are not derived from `retry_ledger.json`, and
  `memory_free_mib` is null in every `shared_card` row because the key is not in
  `chunk.json`. → K5, K6.

## C2: `other_section_10_checks`

| Item | Status |
| --- | --- |
| Thinking ≤ 1 % | 0/6,611 calls carry reasoning tokens. Pending K3 (key presence). |
| Parse failures ≤ 20 % | 0/6,611. Pending K3 (key name). |
| A5 fallback ≤ 1 % | 0/2,675 forecasts (mirror). Pending K4 (signed `fallback_stop`). Staging also re-checks. |
| Caps W=20 / 80 calls | Met: per-campaign check in the script plus chunk `W`/`llm_cap`. 246 campaigns ended on 20 runs and 6 on the 80-call cap (252 total). |
| 600 s budget | Met: `budget_hit = 0` (script gate). The reports give a maximum worker wall of 2–8 s. |
| Pins / GPU class | Met: one `gpu_model` "NVIDIA RTX 6000 Ada Generation" and one chunk-manifest hash. The signed entry re-verified the binary, model and route at each chunk start (all rc 0). |
| Shared card | Met: no `budget_hit`/OOM at all, so no coincidence with co-tenants is possible. Co-tenants recorded: 01–06 none; 07–09 0 at start and 1 at end; 10–14 1 at start. |
| Retries / infra attempts | Roots a03 01–07, a04 08, a05 09–14; no pre-admission refusal counted. a01/a02 are void and sealed. Pending K5 for per-chunk `retry_ledger` (01/02 expected `[a02 infrastructure_lost, a03 current]`). |
| `driver_exit` | `DONE`, `RUN_ID`, no `STOP.json`, 14 status rc 0 (script). Pending K6 for the `run_done` line. |

## Host commands for Compute (read-only; prints counts, classes, locations and hashes only)

Run these on Ada as `zli538`. Save the output as `captures/admission-review-checks.txt` and
commit it **with the 14 `classification-NN.json` captures**, force-added. The captures hold
counts, trial IDs and exception first lines, and no metric.

```bash
C=/data1/zli538/paperb_d3b_admission_20261209/completion-20261209T2050Z
R=/data1/zli538/paperb_d3b_prod_20261208
python3 -I -B - "$C" "$R" <<'PY'
import collections, hashlib, json, pathlib, re, sys
C, R = map(pathlib.Path, sys.argv[1:3])
raw = (C / "COMPLETION.json").read_bytes()
print("K0 completion", hashlib.sha256(raw).hexdigest())
comp = json.loads(raw)
nodes = ["digits_mlp","openml_breast_w","openml_climate","openml_credit_approval",
         "openml_ionosphere","openml_sonar","tabular_mlp"]
roster = [(a, n) for n in nodes for a in ("A3", "A5")]
frame = re.compile(r'File "([^"]+)", line (\d+)')
for i, (arm, node) in enumerate(roster):
    tag = f"{i+1:02d}"
    att = "run-20261208a-attempt-0" + ("3" if i < 7 else "4" if i == 7 else "5")
    p = R / att / "chunks" / f"{tag}-{arm}-{node}"
    cap = (C / f"classification-{tag}.json").read_bytes()
    print("K1", tag, hashlib.sha256(cap).hexdigest() == comp["chunks"][tag]["evidence_sha256"])
    classes = collections.Counter(); charged = succ = pre = 0
    for runs in sorted((p / "campaigns").glob("*/runs.jsonl")):
        for line in runs.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)["record"]; mode = r.get("worker_mode")
            if mode == "control_plane":
                continue
            if mode == "local_worker_precheck":
                pre += 1; continue
            charged += 1
            if r.get("execution_status") == "success":
                succ += 1; continue
            ref = pathlib.Path(r.get("raw_log_ref") or "/nonexistent")
            text = ref.read_text(errors="replace") if ref.is_file() else ""
            msg = next((l[len("FAILURE_MESSAGE="):] for l in text.splitlines()
                        if l.startswith("FAILURE_MESSAGE=")), "")
            m = re.match(r"\s*([A-Za-z_][\w.]*)\s*:", msg)
            cls = m.group(1) if m else ("<no-message>" if not msg else "<unparsed>")
            frames = frame.findall(text)
            loc = (pathlib.Path(frames[-1][0]).name + ":" + frames[-1][1]) if frames else "<no-traceback>"
            classes[(r.get("failure_category"), cls, loc)] += 1
    row = comp["chunks"][tag]
    print("K2", tag, "charged", charged, "succ", succ, row["successes"], "pre", pre,
          row["proposal_precondition_failed"])
    for (cat, cls, loc), n in sorted(classes.items(), key=str):
        print("K2", tag, cat, cls, loc, n)
    keys = collections.Counter(); calls = 0
    for ev in sorted((p / "campaigns").glob("*/events.jsonl")):
        for line in ev.read_text().splitlines():
            if line.strip():
                e = json.loads(line)
                if e.get("event_type") == "llm_call":
                    calls += 1; keys.update((e.get("payload") or {}).keys())
    print("K3", tag, "calls", calls, "payload_keys", sorted(keys.items()))
    for cr in sorted((p).glob("retry_ledger.json")):
        led = json.loads(cr.read_text())
        print("K5", tag, [(a["attempt_id"], a["state"]) for a in led["attempts"]])
    if tag in ("07", "08"):
        c = json.loads(cap)
        print("K7", tag, [(x["trial_id"], x["raw_log_ref"], x["raw_log_sha256"]) for x in c["runtime_errors"]])
PY
A5=$R/run-20261208a-attempt-05
grep -c '^.* run_done run_id=d3b-prod-20261208-a chunks=14 ' "$A5/driver.log"; cat "$A5/DONE"; test ! -e "$A5/STOP.json" && echo K6 no-STOP
```

**K4: the signed A5 fallback check** (pinned code, campaign interpreter):

```bash
R=/data1/zli538/paperb_d3b_prod_20261208
cd "$R/code" && test "$(git rev-parse HEAD)" = ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3 && \
PYTHONPATH="$R/code:/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada:/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208" \
/data1/zli538/paperb_d3a_20261129/venv/bin/python -I -B - "$R" <<'PY'
import json, pathlib, sys
sys.path[:0] = __import__("os").environ["PYTHONPATH"].split(":")
from r1.c3.d3_sidecar import fallback_stop
R = pathlib.Path(sys.argv[1])
dirs = [R/"run-20261208a-attempt-03/chunks"/d for d in ("02-A5-digits_mlp","04-A5-openml_breast_w","06-A5-openml_climate")] \
     + [R/"run-20261208a-attempt-04/chunks/08-A5-openml_credit_approval"] \
     + [R/"run-20261208a-attempt-05/chunks"/d for d in ("10-A5-openml_ionosphere","12-A5-openml_sonar","14-A5-tabular_mlp")]
streams = [[json.loads(l) for l in ev.read_text().splitlines() if l.strip()]
           for d in dirs for ev in sorted((d/"campaigns").glob("*/events.jsonl"))]
print("K4", json.dumps(fallback_stop(streams), sort_keys=True))
PY
```

**Expected outputs. The digest stands only if every line matches:**
- `K0` prints `922f5ae7…`, and all 14 `K1` lines print `True`.
- `K2`, per tag: `charged` equals the table, and `succ`/`pre` equal the receipt.
  - Every failure row is either category `invalid_config` with a value-validation class
    (no traceback into training code), or the six `runtime_error` rows `ParserError` at
    the config load.
  - No other category, class or location appears.
  - The `invalid_config` total per tag equals the table.
- `K3`: `calls` per tag summed equals 6,611. `payload_keys` shows the real names of the
  parse-failure and reasoning fields.
  - If `parse_failed` is not a key, the parse count must be redone with the actual key.
  - If no reasoning or usage field is recorded at all, write that down. Thinking is then
    attested by the pinned thinking-off route plus 0 reasoning-bearing calls, and staging
    re-checks per-call tokens.
- `K4`: `forecasts` 2,675, `fallbacks` 0, `stop` false, with no exception.
- `K5`: tags 01–02 `[('a02','infrastructure_lost'),('a03','current')]`; 03–07 `[('a03','current')]`;
  08 `[('a04','current')]`; 09–14 `[('a05','current')]`.
- `K6`: `1`, `DONE`, `K6 no-STOP`.
- `K7`: the tag-07 and tag-08 incidents name different log paths, under a03 and a04.
  They share the trial ID because both arms draw the same per-instance manager seed
  stream. Confirm the two log hashes, which may legitimately be equal.

If any line differs, do not post the digest. Fix the projection, rebuild with the pinned
builder, and re-review.

## Conditions

- **R1 (C1).** Run K1, K2, K5 and K7 and commit the output with the 14 captures. Each
  `invalid_config` and `runtime_error` row must classify by exception class and location
  as above. `other_worker_failures` is 0, so no runtime error can be hidden there, but K2
  also proves none is hidden inside `invalid_config`.
- **R2 (C2).** Run K3, K4 and K6 and confirm the expected values. Record the actual
  payload key names in the completion README.
- **R3 (script follow-up, not blocking this digest).** If the classifier is reused, it
  should:
  - classify `invalid_config` from the log (g1);
  - check the ParserError location (g2);
  - fail on missing parse/reasoning keys rather than count 0 (g3);
  - call the signed `fallback_stop` (g4);
  - derive `driver_exit` and per-chunk infra attempts (g5).

**Accepted digest, conditional on R1 and R2 printing the expected values with no rebuild:**
`ADMISSION.json` sha256 `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30`.

FINAL VERDICT: ACCEPTED WITH CONDITIONS R1–R2 (receipt internally consistent across all 14 chunks; partition, pooled 673/5,012 = 13.4278 %, seals 01–08 = allowlist a065e22f and 09–14 = chunk reports, builder 3dbc2309 provenance met; C1 classification by exception class + location and C2 key-name/fallback/run_done/ledger attestations need the listed read-only host checks K1–K7 before the coordinator posts ADMISSION sha256 73287077…; R3 script follow-ups non-blocking) @ 877fa9a2cb97cb918a03fd53639642fa1e261dbf

## Addendum (10 Dec 2026): host checks K0–K7

**Reviewed.** `compute-20261210-d3b-admission-checks` @ `41c105bb85c181a2d7830a7ecb5d3a84935a86fe`,
report 156 on `coord/compute` @ `40b32969`. These are committed bytes only. No receipt
changed, and `ADMISSION.json` is still `73287077…`.

**Independently verified from the committed captures.**
- **Capture hashes.** The 14 committed `classification/classification-NN.json` files hash
  to their `evidence_sha256` in `COMPLETION.json`, 14/14. This is K1, verified by me
  rather than taken from Compute's printout.
- **Per-campaign rows.** Across 252 campaigns the rows sum exactly to the receipt's per-tag
  successes, `invalid_config`, pre-execution counts and runtime-error lists. Other failures
  are 0 everywhere and every campaign has `worker_runs ≤ 20`.
- **Campaign endings.** 246 campaigns ended on `worker_runs` and 6 on `llm_call_cap`.
- **Categories and calls.** The categories total `invalid_config` 667 and `runtime_error` 6,
  with no `budget_hit`/OOM. LLM calls total 6,611.
- **Worker successes.** **No campaign has zero worker successes.** The lowest per-campaign
  count is 8, in tag 05.
- **Runtime errors.** All six runtime errors are `yaml.parser.ParserError` with first line
  `ParserError: while parsing a flow mapping`.

**(a) K2 deviation: benign; R1 is satisfied.** My K2 regex expected a `Class:` prefix and a
Python frame. Its output as written is still informative:
- **No traceback anywhere.** No failure log among the 673 contains any
  `File "…", line N` frame. My own frame regex ran over every failed run's log and
  returned `<no-traceback>` for all 673, so the supplement's "no traceback in any failure
  log" claim is verified by the review's own code, not only by the supplement.
- **How exceptions are reported.** The six exceptions are reported as `ParserError: …`.
  That is the `Class:` form, and K2 caught all six.
- **The 667 `invalid_config` rows.** None of them begins with an `Identifier:` exception
  prefix (`<unparsed>` for all 667). An uncaught or caught worker exception of any other
  class would have shown up in the same `Class:` form and been listed. None was.
- **Coverage of the supplement.** It splits the 667 into 511 "not in allowed values" and
  156 "outside allowed range", which is the harness's value-validation wording. Per tag the
  splits sum exactly to the receipt's `invalid_config`: 87+12, 77+19, 16+42, 29+31, 61+14,
  57+14, 56, 45+1, 38+12, 45+11. Together with the six ParserErrors at the YAML position
  (`<unicode string>`, line 6, column 15) it covers **all 673** failed charged runs, with
  no unclassified remainder.

**Conclusion on (a).** No non-admitted runtime error is hidden in `invalid_config` or
`other_worker_failures`. The supplement's source is not committed, only its output. That
gap is a record-completeness issue, not an admission blocker, because the exclusion above
rests on the review's own K2 output (condition A1).

**(b) K4 deviation: benign; R2 is satisfied.** `fallback_stop` is a pure function over the
event streams. The import fails only because `r1.c3.control` imports the harness at module
load. `AR_HARNESS_ROOT=/data1/zli538/paperb_d3a_20261129/repo/harness` is the value the
production wrapper exports (`HARNESS=…`; `export AR_HARNESS_ROOT="$HARNESS"`), so it is
the right variable and value. It does not change any input. Result:
`forecasts 2675, fallbacks 0, share 0.0, stop false`, and the signed consistency check
against `prior_unavailable` events raised nothing.

**Other K results.**
- **K0.** Prints `922f5ae7…`.
- **K3.** The real keys are `parse_failed`/`parse_ok`/`reasoning_tokens`, present on every
  call. `parse_ok` is true on 6,611/6,611 and `parse_failed` on 0, so the 20 % gate is met.
  The classifier counted `reasoning_tokens is not None` as 0 while the key is present on
  every call, so the values are null. The server reports no reasoning tokens, and the
  pinned thinking-off route holds, so thinking ≤ 1 % is met under the repository's
  reasoning-token convention.
- **K5.** Ledgers as expected.
- **K6.** One `run_done … chunks=14` line, `DONE`, no STOP.
- **K7.** The tag-07 (a03) and tag-08 (a04) incidents are distinct files with identical
  bytes (`5711a23c…`). That is consistent with the same per-instance manager seed giving
  the same truncated proposal at trial 11, and with logs that carry no timestamp or path.

**Condition (non-blocking).**
- **A1.** Commit the K2 supplement's classifier source next to its output, before the m5
  handoff. Fix g1–g5 in `classify_d3b_charged_runs.py` before any reuse (R3).

R1 and R2 are closed.

ADMISSION DIGEST: ACCEPTED 7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30
