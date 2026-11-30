# Independent Tier E review of the D.3b sidecar note and smoke spec

## Initial review

**Verdict: NOT ACCEPTED**

**Code-Commit: `a42c44a52a000189a8795373e4a94c9c1251e97f`** (reviewed against base `0b5b4b04dcc729d4cb444636948629a632a85e04`; 2 files changed: `D3B_AUTHORIZATION_DRAFT_20261130.md` and the new `D3B_SAME_JOB_SMOKE_SPEC_20261130.md`)

I edited nothing, launched nothing, used no secrets and read no labels or eval data. I did not hash the rev 7 file myself because `shasum` was denied. Its SHA-256 `2596…93af` is taken as cited.

## Blocking finding

**F1. The spec never says which Python environment runs the controller, and that process needs the serializer and booster libraries.**
- The spec pins only the sidecar's environment: "Use the venv that produced the A5 training and calibration" (smoke spec, Inputs 1).
- But the A5 controller loads all six serializer tokenizers in its own process. `r1/c3/d3/adapter.py:398-404` calls `pool_tokenizers()`, which uses `transformers.AutoTokenizer` (`r1/c3/train/serialize.py:70`). This runs both during `check-learned --arm A5` and inside the campaign for every forecast (`d3_sidecar.py:225-231`).
- A3 also loads its booster with `lightgbm` in the controller process (`learned.py:84`).
- Rev 7 §2 pins the campaign venv with the audit shim (pandas, scikit-learn, NumPy, SciPy). `d3b_image_route_20261130/RECORD.md:75,107` records that this venv lacks torch. No public record shows it has `transformers`, `tokenizers` or `lightgbm`.
- Result: the `python -m r1.c3.d3.campaign_chunk check-learned …` commands in Inputs 3, and cases 01–03, can't be run as written. If an operator runs them under the P.4 venv instead, the smoke no longer matches the production route, where a venv mismatch is a §10 STOP.
- **Fix:** name the interpreter for each process (proposer client/controller, `check-learned`, offline reference, sidecar). Require a recorded import check for `transformers`/`tokenizers` (versions matching the SFT serializer) and `lightgbm` in the controller's environment. If that environment differs from the rev 7 §2 campaign venv, mark it for an author decision under §6/§13 item 13 before launch. The draft note's "Learned path" bullet should say the same.

## Non-blocking findings
- **F2.** Case 06 re-attempts on the "same GPU class". Rev 7 §§2, 3.1 and the draft note say "same GPU model". Use "model".
- **F3.** The 1e-6 per-bin match in case 02 doesn't require the offline reference to use the same dtype, attention implementation, device, batch shape and tokenization as the served path. Those come from the pin (`dtype`, `attn` in `learned.py:168-171`). Without that, a valid run could fail on numerics alone.
- **F4.** Rev 7 §3.1 item 1 asks that a sealed infrastructure attempt record the card's other compute processes and their memory. Case 06 should require a co-tenant snapshot when the `SidecarLost` attempt is sealed, not only at job start and end.
- **F5.** The task card asks whether a candidate adapter can be used for engineering. The answer ("a stub cannot pass the acceptance smoke"; frozen artifacts needed) is implied, not stated. Say explicitly: no, the smoke runs after the arms-frozen record.
- **F6.** The draft note leaves out two parts of R1-D3B-SIDECAR: that the v2.2 image and HTCondor co-residence are not used, and that frozen rev 7 itself is unchanged.

## Checked and consistent
- **Draft note vs R1-D3B-SIDECAR and task card:** route, `/health` digest check before forecasting, reply-level failure → fallback counted toward the 1% STOP, `SidecarLost` → seal and re-run the whole chunk under §3.1, digest mismatch → §10 STOP, `SidecarLost` count reported, zero LLM calls. `sidecar_runtime_and_smoke_sha256s` stays pending before launch, and "the smoke alone grants no launch authority."
- **CLI and interfaces exist with matching flags:** `check-learned` (`campaign_chunk.py:537`), the preflight flags including the A5-only `--base/--host-config/--sidecar-url` rule (`learned.py:197-209`), `bind_a5`, `FrozenA5Pin`, `FrozenA5Loader` (temperature applied once), and `serve.Sidecar(pin, loader)`. Stage-b deployment is still refused (`campaign_chunk.py:567`), so the spec correctly depends on a reviewed wrapper that doesn't exist yet.
- **Client gaps from the desk checks are closed at this tip:**
  - An invalid probability vector now falls back, because `Forecast` validation sits inside the fallback handler (`d3_sidecar.py:188-199`).
  - Header and body reads both happen in the reader thread, so progress keeps being logged while a reply stalls.
  - Digest is checked before bins, which matches case 05's separate invalid-vector check and case 07.
- **Accounting:** `fallback_stop` counts a fallback in both numerator and denominator and stops only above 1%. Case 08 (1 of 100 passes, 2 of 100 stops) is correct. E2 reuse and a sealed attempt are both excluded.
- **Other cases:** wrong digest (health and forecast, tested separately, STOP, no fallback); process loss isolated to the job's own sidecar, never a foreign process, with ownership re-checked after restart; startup, first and last health, closeout and exit code.
- **Co-resident peak:** the offline model is unloaded before the sidecar starts; NVML samples per device and per PID; allocator peaks and co-tenant share reported separately. This covers the task card's "peak GPU memory with the proposer resident."

## Re-check

**Verdict: ACCEPTED**

**Code-Commit: `cd76ff5603b472a9893ef589bb856b283d00cfe7`** (the diff you supplied against base `0b5b4b04dcc729d4cb444636948629a632a85e04`; 2 files: `docs/r1/authorizations/D3B_AUTHORIZATION_DRAFT_20261130.md` and `docs/r1/proposals/D3B_SAME_JOB_SMOKE_SPEC_20261130.md`)

I edited nothing, launched nothing, ran no tests and read no labels or eval data. Bash was denied, so I couldn't run `git` or `shasum`. That means I didn't confirm the worktree HEAD or the rev 7 SHA-256 myself. I did read the files in the worktree: the smoke spec matches the supplied diff line for line, and rev 7 §2 and the Ada environment record match what the spec cites.

## F1–F6: all resolved

- **F1 (blocking) — fixed.** Spec Inputs 3 now names an interpreter for every process:
  - The rev 7 §2 campaign venv runs the controller, proposer client, both `check-learned` commands and the A3 reference. Its path matches rev 7 §2 (`D3_PREDECLARATION_DRAFT_20261129_R7.md:101`), and the shim goes in on `PYTHONPATH` the same way the Ada record applied it (`ENVIRONMENT.md:66-69`).
  - The bound P.4 venv runs the offline A5 reference and the sidecar.
  - In the campaign environment, it requires recorded import checks for `transformers`, `tokenizers` and `huggingface_hub` at the SFT serializer versions, an offline load of all six tokenizer snapshots, and a LightGBM version check against the A3 artifact.
  - If any check fails, the smoke is held, and a changed pin needs an author decision under §6 and §13 item 13. The draft note's "Learned path" bullet says the same.
  - No public record shows those packages in the campaign venv (`ENVIRONMENT.md:27-28` lists only the four audit packages plus `langchain-openai`). The spec handles that correctly by checking and holding rather than assuming.
- **F2 — fixed.** Case 06 and the note both say "same GPU model".
- **F3 — fixed.** The offline A5 path must match the served dtype, attention implementation, device, batch shape and tokenization.
- **F4 — fixed.** Case 06 requires a co-tenant count and memory snapshot when the attempt is sealed.
- **F5 — fixed.** The spec header says the acceptance smoke runs after the arms-frozen record. The candidate adapter is only exercised with a stub in desk tests and can't supply frozen-model parity or the co-resident memory receipt.
- **F6 — fixed.** The note says the v2.2 image and HTCondor co-residence are outside this binding, and that frozen rev 7 stays byte-identical.

## Rest of the task, including the candidate desk plan

- **Note binding:** matches R1-D3B-SIDECAR. It covers the route, `/health` digest check before forecasting, reply-level failure → fallback counted toward the 1% STOP, `SidecarLost` → seal the chunk and re-attempt under §3.1, digest mismatch → §10 STOP, a separate `SidecarLost` count, zero LLM calls, and `sidecar_runtime_and_smoke_sha256s` still pending.
- **Spec coverage:** every item the task card lists is covered by the inputs, cases 01–09 and the compute receipt, including peak GPU memory with the proposer resident.
- **Desk plan:** the three test files exist, and `assemble.check_stage_b_fallbacks` exists (`r1/c3/d3/assemble.py:54`). Case 08's thresholds are right: 1/100 passes and 2/100 stops, because the STOP fires only above 1%.

## Non-blocking notes

- **N1. Case 08's `SidecarLost` control is ambiguous.** `check_stage_b_fallbacks` only takes attempts the operator's records have already admitted. If a chunk's status isn't `complete`, it raises `AssembleStop` rather than skipping it (`assemble.py:73-74`). Passing the sealed `SidecarLost` attempt into the call would therefore stop the replay instead of "not entering either count". The spec should say the attempt is excluded by the retry record and, if passed in, is refused, not counted.
- **N2. No pre-freeze test output is in the diff.** The tip commit is titled "Record the pre-freeze candidate adapter checks", but the diff only has the plan and the command. The coordinator should get the tested code SHA and test output from the worker before treating those checks as done.

The runtime receipt and the formal same-job smoke are still pending under acceptance item 3, after the arms-frozen record. This verdict gives no launch authority.

## Exact correction re-check

**Verdict: ACCEPTED**

**Code-Commit: `89918352128a6247093b7aa655885a5bbea3f2b5`**

The N1 correction holds. The only change in the supplied diff is the case 08 row in `docs/r1/proposals/D3B_SAME_JOB_SMOKE_SPEC_20261130.md:119`.

- **What it now says:** the operator's retry receipt excludes the sealed `SidecarLost` attempt from the admitted paths, and supplying that attempt is checked separately and must be refused. This matches the code. `check_stage_b_fallbacks` only accepts attempts that have already been admitted (docstring at `r1/c3/d3/assemble.py:57-59`). It raises `AssembleStop` for any chunk whose status isn't `complete` (`assemble.py:73-74`), so a lost attempt is refused rather than skipped or counted.
- **E2 control:** "adds nothing to either count" matches case 02, where a reused E2 adds no request, numerator or denominator.
- **Unchanged:** the 1/100 pass and 2/100 STOP thresholds, the event identity check, the zero-LLM-calls check and the recorded fields are the same as before.
- **Worktree check:** the worktree copy of line 119 matches the diff exactly.

**N2:** I took the `48 passed in 12.61s` output as you supplied it and didn't run it myself. The output names neither the commit nor the command it came from. Before treating the pre-freeze candidate adapter checks as done, the coordinator should record that it was run at the commit above.

**What I didn't check:** I made no edits, ran nothing, and read no labels or secrets. I only read the two files above. Without git I didn't confirm that the worktree HEAD equals the Code-Commit.

The runtime receipt and the formal same-job smoke are still pending after the arms-frozen record. This verdict doesn't authorise a launch.
