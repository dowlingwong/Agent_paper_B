# D.3b launch note — independent tier-E review (Claude)

Reviewed-Branch: local-20261208-06-d3b-launch-note-final @ 37c91fcc5fd2e52ee09a3cb9d94687bc3db351fc
Note: docs/r1/authorizations/d3b_20261208.md (unsigned bytes sha256 7d3dc97305aec5ef48263a4f9e1bd5a4dc95e1fe0700e4e6240ff22be4994173)
Paper-Commit: ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3
Verdict: CHANGES REQUIRED (two text-only MAJOR findings; the gate simulation passes 14/14)

## What I reviewed and how

- I worked in a fresh scratch clone of `dowlingwong/Agent_paper_B`, fetched in full, and used committed bytes only.
  I opened no sealed payload, label or credential.
- The delivery is one commit, `37c91fcc`, on top of main `f376e2f2`. It adds five files: the canonical note, the
  signature draft, `SHA256SUMS.launch-note`, the production roster `chunk_roster.20261208.json` and the production
  deployment `deployment.20261208.draft.json`. Main has since advanced to `36a0f22d`, adding the docs-only smoke erratum
  `2d972c73`. The merge with main is clean.
- `r1/` is byte-identical between `ee80538c` and `37c91fcc`.
- Hashes recomputed on committed bytes. Every one matches:

  | Item | SHA-256 |
  | --- | --- |
  | note, unsigned | `7d3dc973…4173`, equal to `SHA256SUMS.launch-note` |
  | roster | `a56276f0…0b6` |
  | deployment | `22e20cc9…bc10` |
  | campaign manifest | `e3a6db2b…779f` |
  | launch-commit review 2 | `8a342033…cd05`, with `Code-Commit: ee80538c…` and `Verdict: ACCEPTED` |
  | arms-frozen record | `4818c70b…d178` |
  | smoke receipt | `3774fc4e…c8ac` |
  | analysis | `e10118d3…` |
  | analysis tests | `704b599d…` |
  | constants | `4f5f686b…` |

## Check 1: the gate simulation

**Simulated main.** I made a temporary local branch and did not push it. It is `origin/main` (`36a0f22d`) merged with
`37c91fcc`, plus two changes:
- In the note's key block I changed only `approved: false` to `approved: true` and the `signed_by` placeholder to
  `signed_by: author`.
- In PLAN §10 I added a simulated `### 8 December 2026 (d)` section with the exact `R1-D3B-LAUNCH` row given below.

**Fake origin.** I pushed that branch as `refs/heads/main` to a local bare repository. I then cloned it, detached at
`ee80538c`, so `published_main()` resolved against the fake origin through `ls-remote`. The clone used harness
`9bb41680` at `AR_HARNESS_ROOT` and `/Users/wongdowling/anaconda3/bin/python3.11 -I`.

**Inputs.**
- The campaign manifest came from `adapter.load_manifest(campaign_manifest.draft.json)`.
- The launch dict per roster row was `launcher=ssh`, `host=ucrtasl`, `manifest.sha256=e3a6db2b…` and
  `retry_ledger.run_id=d3b-prod-20261208-a`. It also carried that row's stage, arm, node, W, cap, repetition and seeds.
- The args were the canonical note path, the production deployment and roster, and the arms-frozen record.

| Simulation | Result |
| --- | --- |
| Signed note and PLAN row; `read_authority` for each of the 14 roster rows. This runs `note_fields`, both `plan_row` checks (`R1-D3B-LAUNCH` and `R1-D3B-ENV`), the A3 reproduction digest, the run, harness, constants and rev 7 pins, `verify_checkout` (HEAD equals the paper pin, ancestor of main, clean `r1/`, review digest, Code-Commit and Verdict), the deployment and prior pins, `verify_roster`, the published arms-frozen record, both published receipts and `verify_receipts`. | **PASS 14/14** |
| The digest of the published note from that main | `a9cc587b229be93154d52bdc3569caff74115702cbfc62f5e4b47336e7cec609` |
| Negative control: launch node not in the roster | refused: "launch is not a chunk in the signed D.3b roster" |
| Negative control: run ID `…-b` | refused: "run, harness, constants or rev 7 pin differs" |
| Negative control: engineering `deployment.draft.json` | refused: "deployment differs from its signed SHA-256" |
| Unsigned note published as is, with a PLAN row carrying the unsigned digest | **refused 0/14**: "D.3b needs the signed two-arm Ada note" |

**Other checks at the paper pin.**
- `pytest r1/tests/test_d3b_stage_b_launch.py r1/tests/test_d3_analysis.py`: 59 passed.
- `python -m r1.c3.d3_verify_namespaces`: PASS, 160 seeds in 20010–20801.
- The run ID `d3b-prod-20261208-a` appears on main and on `coord/coordinator` only in the drafts, so it is unused.

**Key block.** The note has exactly one ```` ```text ```` block and no duplicate keys. It carries every field that
`d3b_launch.py` reads. `approved` and `signed_by` are left for signature. It has `a6_entered: false`,
`sidecar_decision: R1-D3B-SIDECAR` and `sidecar_route: ada_direct_p4_venv_same_job`.

## Check 2: scope against the author's directive

The note matches the 8 Dec directive and the 30 Nov draft:
- **Nodes:** the seven T0 nodes, listed by name. They equal the manifest's `nodes` and the roster.
- **Instances:** 126 instances, seeds 6201–6218 at repetition 0, as in D.3a, with D.3a's pairing of starts,
  train/split seeds, the D26 stream and audit seeds.
- **Campaigns:** A3 and A5 × 126 = 252 campaigns, in 14 node-by-arm chunks (roster: 14 rows, all with `W=20` and
  `llm_cap=80`).
- **Controller:** `append_only_summary`, with A2's rule layer, screen, threshold and KG verify and the frozen A1/A2
  constants.
- **Verify seed:** `20000 + 10·b + p` under `vary`, matching rev 7 §4.1 line 192.
- **Audit seeds:** `6700 + 10·(seed−6201) + k`. This equals rev 7's `6700 + 10 i + k` (6701–6880).
- **A6 and gate:** `a6_entered` is false, the run is under R1-D3B-UNCONDITIONAL and there is no gate wait.
- **Audit and analysis:** the audit is on deepthought under §7.2 (16 workers, ≥10 of 40 cores free) and §7.1. The
  frozen analysis runs once and reproduces the D.3a family exactly.
- **Contrasts:** the five two-sided Holm contrasts at α = 0.05.

I found no change to the design, the cap, the nodes, the instances or the seeds.

**Results table.** The table is declared with every column the author asked for. The author's "skipped runs" is split
into rule skips and value skips. The table includes the A0, A2, A3 and A5 rows plus the paired contrasts with
intervals. It takes A0 and A2 from the sealed D.3a rows, which carry tokens per the smoke and capacity review's basis.
See m1 for "actual numbers only" and for what the Kev column will hold.

## Check 3: capacity

All capacity figures equal the accepted smoke and capacity review §2.3:
- **Layout:** one card at a time; parallel chunks would need an author amendment, and the note does not propose them.
- **Wall time:** ≈12.7 h expected (9.4–38.5).
- **Proposer:** ≈12.3 held device-h (9.0–37.9).
- **Kev sidecar:** ≈0.11 GPU-h (≲0.34, or ≈1.0 if production prompts are three times as long), reported separately
  and inside the same lease.
- **LLM:** ≈6,720 calls, 9.8 M prompt tokens and 0.93 M completion tokens; at most 20,160 calls.
- **Audit:** ≈18 min and ≤4.8 worker-CPU-h.

The smoke receipt values the note quotes match the receipt bytes I spot-checked: the 31,768 / 49,140 MiB joint peak,
the PID MiB, the torch peaks, 535/119 tokens and 184.688 s held.

The **45 held device-hour** figure is presented as a reporting threshold for the author to confirm, not as a STOP,
under R1-NO-TIMEOUT (3). That is correct. It sits above the 38.5 h cap-binding scenario. See m3.

## Check 4: disclosures

| Required disclosure | In the note? |
| --- | --- |
| R1-D3B-ENV differences: ports, the P.4 3.12.10 / torch / transformers sidecar, the `d0c16787…` 8-package wheel-only overlay visible to workers, byte-bound venv, interpreter and shim, A3 3.11.12 vs 3.13.15, 3,355 rows, 1.11e-16, six tokenizers | yes |
| Paper-code differences since `421559da` | yes |
| m2 (MeasuredLoader), m3 (fresh-E2 trigger), m4 (A3 reference) and m5 (the 20 GiB scope is not exercised by the smoke) | yes; the label source is unstated (n1) |
| A5 kernel-pin scope | yes; it agrees with the record's `kernel_config_scope` |
| The smoke review's three minors and the Compute erratum | yes |
| The two STOPped smoke attempts, a and b | **no**: see M1 |

## Check 5: PLAN row and publication hash

**Which hash.** The coordinator computes the SHA-256 of the canonical note file *after* setting only `approved: true`
and `signed_by: author`. That is the byte string `git show <main>:docs/r1/authorizations/d3b_20261208.md` returns,
with no other edit and no line-ending change.
- For the current bytes, that hash is `a9cc587b229be93154d52bdc3569caff74115702cbfc62f5e4b47336e7cec609`. I verified it
  as the gate's own `digest(published_bytes(...))`.
- Any text fix (M1, M2) changes it. Recompute it after the fix.

**The row.** `plan_row` needs exactly one row inside `## 10.` that starts `| R1-D3B-LAUNCH | ` and contains the
backticked note path, the backticked signed digest and the backticked paper commit:

```markdown
| R1-D3B-LAUNCH | Use the signed D.3b closed-loop authorization `docs/r1/authorizations/d3b_20261208.md` (sha256 `<signed-note-sha256>`) with paper commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. |
```

**Dated heading.** On current main the next suffix is **(d)**: §10 already has 8 December (a), (b) and (c). The prose
in `LAUNCH_SIGNATURE_DRAFT_20261208.md` is accurate. Add the M2 sentence and the m2 card wording to it, and quote the
author's reply verbatim, including the 45 device-hour confirmation.

## Findings

### BLOCKING
None.

### MAJOR

**M1. The two STOPped official-smoke attempts are not disclosed.**
- The note names only attempt `d3b-smoke-eng-20261208c`.
- It omits attempt a (card 0, admission refused because another user's process appeared on the leased card) and
  attempt b (card 1, a NaN in the A3 reference's diagnostic feature row broke strict JSON).
- Attempt b's code-path fix is why the paper commit is `ee80538c` and why there is a second launch-commit review.
- The coordinator's checklist requires this disclosure. Add to "Smoke disclosures", for example:

> Two earlier official attempts stopped before any case passed. `d3b-smoke-eng-20261208a` (card 0) was refused at admission when another user's process appeared on the leased card. That was an infrastructure failure. `d3b-smoke-eng-20261208b` (card 1) stopped on a smoke-fixture defect: a NaN in the A3 reference's diagnostic feature row failed strict JSON, while the booster outputs were finite. The fix is paper commit `ee80538c`, accepted by the second launch-commit review, and attempt c passed at that commit. Both FAIL receipts are preserved. Together they held about 0.031 device-hours, with no proposer call or forecast.

**M2. The note does not say how the terminal audit, G7 and the single analysis run are authorized after the
campaigns.**
- At the paper commit, `r1/c3/d3/audit_launcher.py` is D.3a-only. It pins `RUN_ID = "d3a-prod-20261128-a"`, the D.3a
  campaign note, phase `d3a_terminal_audit` and the `R1-D3A-TERMINAL-AUDIT` addendum row.
- So the D.3b audit needs new or generalized launcher code at a separate, reviewed audit checkout.
- D.3a's precedent was a separately signed author addendum (`R1-D3A-TERMINAL-AUDIT`, 1 Dec).
- R1-STAGE-APPROVAL (1) asks the stage record to name the fields or conditions the coordinator may complete after
  approval.
- The author should decide this at signature. Add one paragraph. I recommend the option that fits R1-STAGE-APPROVAL:

> **After the campaigns.** The terminal-audit launcher at the paper commit serves D.3a only. The D.3b terminal audit, G7 assembly and the single frozen analysis run use a separate audit checkout. This signature authorizes them as specified above. The coordinator binds that checkout after independent tier-E acceptance and publishes a PLAN §10 row `R1-D3B-TERMINAL-AUDIT` naming the audit code commit and review digest, without a further author signature. A change to the audit seeds, σ_node, the outcome-row schema, the frozen analysis or its tests, or the Holm family returns to the author.

If the author prefers D.3a's pattern, the paragraph should instead say that a separate audit addendum will come back
for signature.

### MINOR

**m1. The results-table rules leave the Kev column and "actual numbers only" implicit.**
- The production path records only the sidecar-reported `compute_s`, as `sidecar_reported_compute_seconds` in
  `assemble.py`, from a `perf_counter` in `serve.py`. That is service elapsed time, not CUDA-event GPU time.
- So under the note's own rule, the author's "Kev sidecar GPU time" cell will read "unmeasured", with service seconds
  beside it.
- Say this plainly, and add: "Every cell is an observed value from sealed records. No estimate or projection
  appears; a cell without an accepted measurement reads `unmeasured`, and a non-applicable one reads `n/a` (A0, A2,
  A3 for Kev)."

**m2. "On one RTX 6000 Ada" and "one empty Ada card" can be read as one fixed card for all 14 chunks.**
- Admission is per chunk, and retries need only the same GPU model.
- Write "sequentially, one card at a time, on any RTX 6000 Ada card that is empty at that chunk's admission", in both
  the note and the PLAN prose.
- Otherwise a card becoming occupied mid-stage would look like a change of scope.

**m3. The threshold's accounting basis is not stated.**
- State that the 45 held device-hours counts every held lease of this run, including sealed infrastructure-loss
  attempts and per-chunk startup.
- State that reaching it is reported to the author at once (R1-NO-TIMEOUT (3)). The note says "triggers a report".

### NIT

**n1.** The labels "m2–m5" come from `D3B_OFFICIAL_SMOKE_DRIVER_CLAUDE_REVIEW_20261208.md`. The capacity section's
"three minor findings" are the smoke-pass review's m1–m3. Name the source review for each set, since m2 means
different things in the two reviews.

**n2.** The production deployment and roster carry `"approved": false`. The gate does not read these fields, and
flipping them would break the bound hashes. Say "leave as is" in signature-draft step 4, which already limits edits to
the note's two key lines.

**n3.** The code compares the configured scope strings and checks CPU affinity inside the campaign. It does not read
the live cgroup memory limit. When the first chunk runs, Compute should capture `/proc/self/cgroup` and the scope's
`MemoryMax` / `MemorySwapMax` as the "check scope entry" evidence (m5).

**n4.** The erratum link is an absolute pinned blob URL, because the note's base predates `2d972c73`. It works. After
publication on main, a relative link would also resolve.

## Exact key block the author signs (after the M1/M2 text fixes the block is unchanged; only the two lines flip)

```text
approved: true
signed_by: author
label: EVIDENCE
phase: d3b_closed_loop
run_id: d3b-prod-20261208-a
predeclaration: docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
predeclaration_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
analysis_sha256: e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb
analysis_tests_sha256: 704b599d17fa7241e75324f4a179cf09aae5ec280fcdda4f39dc7746c43f5229
constants_file_sha256: 4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93
harness_commit: 9bb416805175149eb87b71f28d77530572aa4bce
paper_commit: ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3
review_path: docs/r1/reviews/D3B_LAUNCH_COMMIT_REVIEW_2_20261208.md
review_sha256: 8a3420335697a8dba4927cb75f014317805765641296bf744b7852195131cd05
arms_frozen: docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md
arms_frozen_record_sha256: 4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178
a3_model_calibration_sha256s: 0f54e1ae3bba649a1bf8beb07a26b5b64fb0a2e87eb1eef3952b4865152a5bf3 dcc60720dcbdb2371a8a13061357c715d3f2c98ac0f4dcede21aa5a4eedb78d8
a5_adapter_head_calibration_sha256s: 6783cfd2d77b6d54ff75b12878799ae1d9c7afbffd9452306e3fa0304057b8e8 df9271c83c0966e87a28e150c7604a0ab41e7a62e16d12eabdc570661690645f 51dc1879d0458af75c8c0e8e9aa58d4c1e31a33342fc9e68c2f2b5bbeb57f551
a6_entered: false
d3a_run_id: d3a-prod-20261128-a
d3a_sealed_table_analysis_sha256s: 85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0 e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3
deployment_manifest_sha256: 22e20cc9a646648827da65a1a9728c3709cee3dc6da4bfc89c538333d0c6bc10
sidecar_decision: R1-D3B-SIDECAR
sidecar_route: ada_direct_p4_venv_same_job
a3_environment_reproduction_sha256: 7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc
campaign_environment_receipt: docs/r1/reports/d3b_env_receipt_launcher_20261208/campaign-environment-receipt.json
campaign_environment_receipt_sha256: 7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533
same_job_smoke_receipt: docs/r1/reports/d3b_smoke_20261208/captures/d3b-smoke-eng-20261208c/receipt.json
same_job_smoke_receipt_sha256: 3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac
```

**Recheck scope.** The fixes touch only prose outside the key block, plus the PLAN prose. A narrow diff-only recheck
can then accept them. That recheck should cover four things:
- the key block is byte-identical;
- the new `SHA256SUMS.launch-note` is right;
- the recomputed signed-note digest;
- a rerun of this gate simulation.

FINAL VERDICT: CHANGES REQUIRED (M1 smoke a/b STOP disclosure; M2 post-campaign audit/G7/analysis authority; both text-only; gate simulation PASS 14/14, unsigned note refused) @ 37c91fcc5fd2e52ee09a3cb9d94687bc3db351fc
