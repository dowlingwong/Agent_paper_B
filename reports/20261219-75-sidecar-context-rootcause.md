# compute/20261219-75 addendum 21 — joint root-cause steps 1–4: production sidecar states are ≤467 tokens (0/50 >1,024); fixture used T0 manager prompts; revised pre-specification proposed; no submission

- **Task ID / base.** `compute/20261219-75` addendum 21 (P0 §4F engineering joint root-cause check; CPU only, no GPU, no third attempt). Fetched `origin/coord/coordinator` `06c983f1214c9b735515b6634b1c0b85995aed6b`; `origin/main` `d0316a5dd1cbead975cd552d2329b797bb1bf91a`; base `origin/coord/compute` `cfbed1e7a1dadc39729884caa4d734ac85c8e12e`. **Pause/holder checked first:** local `PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same holder; tmux pane `%40` live; queue RUNNING. **-63 first and untouched** (fresh read-only 03:16Z: watcher iteration 65, 185 complete attempts, 186 attempt dirs, 61 pair checks pass, 0 nonpass, 0 retried arms, 0 stopped terminals, `pair_hours_used=10.971371502214009` of 243.313125, `services_alive=2`, `return_code=null`; relay last `SHARED_VERIFIED` 03:20:36Z files=86). No §4A/§4F/D.3c file, pair, root, service, charge, lease or protected read touched. No GPU charge; §4F engineering balance unchanged at **1.4475 GPU-h (5,211 s)**.

## 1 · Production path for the sidecar `state`

Traced on `origin/main` `d0316a5dd`:

1. `r1/c3/d3_sidecar.py:225-231` (`D3SidecarRuleController._forecast`) builds the request from the leak-guarded view:
   `prompt = serialize_view(view, self.ctx, tokenizers=self.tokenizers)`; then
   `row = {**row, "prompt": {"state": prompt.state, "proposal": prompt.proposal}}`.
2. `r1/c3/train/serialize.py:180-221` (`serialize_view`) calls `featurize_view(view, node_ctx)` (refuses future
   rows and replays the incumbent), builds `head` from `node_lines` (94–99), `budget_line` (102–110) and
   `incumbent_lines` (113–118), builds `history` only from `view.ledger_prefix` rows before the current trial
   via `history_line` (127–134), creates `DecisionPrompt(state=state_text(head, kept), proposal=proposal,
   question=QUESTION, options=BIN_OPTIONS)` (211–213), and call `fit_history(make, history, toks,
   max_tokens - FRAMING_RESERVE)` (216). `state_text` is at 137–139.
3. **Truncation already applied:** `MAX_TOKENS = 1024` (`r1/c3/train/types.py:28`),
   `FRAMING_RESERVE = 128` (`r1/c3/train/serialize.py:39`), so `fit_history`
   (`serialize.py:148-165`) keeps the largest **suffix** of history for which `render_text(prompt)`
   is ≤ **896 tokens under every tokenizer in `POOL`** (`serialize.py:44-55`: qwen3.5-0.8b-base,
   qwen3.5-4b-base, laya-typed-decisions, startlux-0.8b/2b/4b-instant); oldest history lines are
   dropped first; node description, budget, incumbent, proposal, question and options are never cut;
   `meta.history_dropped` records the drop count. On the 50 cleared T0 rows below, history_dropped = 0
   for all 50.
4. `r1/c3/serve.py:167-171` turns `row["prompt"]` into `DecisionPrompt(state=..., proposal=...)`.
   `r1/c3/train/model.py:328-349` puts `p.state` into the record `state` and builds the branch instruction
   from `p.proposal + p.question`; `kev.model.encode` (`pydeps/kev/model.py:87-105`, `strict=True`)
   tokenizes `user_tokens(tok, rec["state"])` (rewrites `<|name|>` to `<¦name¦>`, `add_special_tokens=False`)
   and rejects if `len(user_tokens) + 1 > max_state = 1024` (the `+1` is the `<state>` token).
   The proposal is **not** part of `max_state`; it is in the branch.
5. **What the fixture did instead:** `replay_fixture.json` (`source_prompts`) took 8 rows from
   `sweep2/s2_c3_inputs/prompts.jsonl` (sha256 `70872a77…`, 50 rows) by sorted-length quantile indices
   0,7,14,21,28,35,42,49 and used the **T0 manager prompt field** `step["prompt"]` directly as the
   sidecar `state` (`reports/…/replay75.py:352-353`: `"prompt": {"state": step["prompt"],
   "proposal": step["sidecar_proposal"]}`). It did **not** use `serialize_view`, the ledger prefix, the
   node/budget/incumbent head, or the 896-token truncation rule. The manager prompt and the production
   sidecar state are different text and different lengths (the manager prompt is much longer).

## 2 · Distribution over all 50 cleared T0 rows the fixture was drawn from

Method: staged the cleared 50-row `prompts.jsonl` (`70872a77…`; only cleared T0 liveness/rerun-2
inputs), its five Stage A source ledgers (each verified against `prompts.jsonl` `ledger_sha256`), the
cleared start files (liveness `digits_mlp__s104/114` from harness `411c6054…` `nodes/digits_mlp/train.py`;
rerun-2 `openml_breast_w__s105`, `openml_ionosphere__s103`, `tabular_mlp__s102` from their root
records), and released `d3_constants.json` sigma_node values (`4f5f686b…`). Built every state with the
**production** `serialize_view` using **all six** pinned `POOL` tokenizers from the local HF cache at
their pinned revisions (`1001bb4d…` etc.; no network). Verified all 7 bundle-v3 Qwen3.5-4B tokenizer
files against the bundle/result hashes (all match). Counted tokens with the pinned sidecar tokenizer
exactly as `kev.model.encode` does: `len(user_tokens(qwen, state)) + 1`. CPU only on deepthought;
no GPU, no §4A/§4F outcome, ledger, audit or cache opened.

**Production sidecar state (`n = 50`):**

| statistic | tokens |
|---|---:|
| min | 179 |
| median | 293.0 |
| p95 | 446.85 |
| p99 | 462.1 |
| max | 467 |
| mean | 303.42 |
| **above 1,024** | **0 / 50 = 0.0 %** (`share_above_1024 = 0.0`) |

`history_dropped = 0` for all 50 rows. **0 % is well below the 1 % production fallback STOP; this is
a fixture-selection/validity defect only.** No production §4F STOP is indicated by this cleared roster.

For comparison, the fixture's chosen input — the T0 **manager prompt** tokenized by the same sidecar
tokenizer — is much larger: min 615, median 928.5, p95 1,318.25, p99 1,384.16, max 1,392, with
**19/50 (38 %) above 1,024** (e.g. `openml_ionosphere__s103-trial-010`: manager prompt 1,104 tokens;
its production sidecar state is 368 tokens). The old length-quantile fixture therefore selected
inputs that overflowed for a reason unrelated to the production serializer.

## 3 · Logged fallbacks in published cleared records

Searched published records on `origin/main` for `prior_unavailable` with a `ContextOverflow` reason:
**0 logged events/records**. The only published `ContextOverflow` records are earlier T0 **Kev**
descriptive-history refusals (`docs/r1/reports/TRACKP_E0V2_DRYRUN_20261026.md:78`,
`TRACKP_E0V2_TWOSTAGE_DRYRUN_20261026.md:42`, `TRACKP_P3A_DRYRUN_20261026.md:18`,
`trackp_e0v2_dryrun_20261026/runs/*/probes/report.json:82-83`), not D3b/D3c sidecar fallback events;
D3b smoke captures log synthetic reply errors (HTTP 503, invalid JSON, missing/non-numeric bins), not
`ContextOverflow`. No cleared log establishes a production ContextOverflow fallback.

## 4 · Proposed revised pre-specification (do not submit; post for Coordinator/Codex review and then stop)

Under addendum 21 step 2 < 1 %, no third attempt runs under this addendum. Proposal for a new card:

1. **Fixture (production-builder states, pre-declared seeded random sample).** Stage the cleared 50-row
   `prompts.jsonl` roster and the same five cleared ledgers/start files; build each sampled step's
   sidecar `state` and `proposal` with the production `serialize_view` (`D3SidecarRuleController`
   path), never from the T0 manager prompt. Exact proposal: **pre-declared seed `20261219`,
   stratified random sample of 8 cleared rows, 2 per node**, ordered by `(node, trial_id,
   ledger_sha256)` using `random.Random(20261219).sample` within each node. The 8 selected rows would
   be: `digits_mlp__s114-trial-002`, `digits_mlp__s104-trial-007`,
   `openml_breast_w__s105-trial-011`, `openml_breast_w__s105-trial-013`,
   `openml_ionosphere__s103-trial-010`, `openml_ionosphere__s103-trial-013`,
   `tabular_mlp__s102-trial-007`, `tabular_mlp__s102-trial-010`; their production states are
   188/308/395/443/368/450/306/380 tokens (max 450, all `history_dropped=0`). Freeze new fixture
   hashes before submission; do not select by length or by outcome.
2. **Non-200 replies — treat exactly as production.** On any HTTP status other than 200, the client
   follows production `D3SidecarPrior.forecast` (`r1/c3/d3_sidecar.py:154-169`): the fallback prior
   answers, `prior_unavailable` is logged and counted in the 1 % `fallback_stop`; record status,
   response body (≤4 KB), raw bytes and exception chain; **never retry** the request. Qualification
   **FAILs** if the sidecar fallback share exceeds the production rule (1 % of forecasts) or on any
   **non-ContextOverflow** error; a ContextOverflow reply is counted as a fallback (and is expected to
   be 0 on these states). Proposer non-200 replies are recorded with status/body/exception chain and
   FAIL the qualification (no fallback exists for the proposer path).
3. **Timing `c` when a fallback occurs.** Never drop, trim, retry or replace a fallback request.
   Measure every proposer and sidecar call's actual elapsed time, including fallback answers, and
   charge all held card-seconds including staging and startup overheads. Compute `c` on the complete
   representative workload with the pre-declared weights and overheads (`K/L/P/X = 0.25`, 20 manager
   calls/campaign, 6 sidecar forecasts per K/P campaign, measured startup/staging divided by 4);
   report the fallback count/share and fallback timings alongside `c`. If the fallback share exceeds
   1 %, the qualification FAILs (no c claim); otherwise `c` includes the fallback cost as measured.
4. **CPU stub check before any GPU submission.** Add a CPU-only preflight that rebuilds every fixture
   state with the production builder and tokenizes every state with the pinned sidecar tokenizer using
   `user_tokens(...) + 1`; **fail closed** if any state exceeds 1,024, any input digest differs, or any
   required fixture field is missing. Also run the client/serving stub over the same fixture (including
   a non-200 case) to prove HTTP status/body/exception-chain recording and no retry; record stub and
   fixture hashes in the submission journal.
5. **Submission status.** Nothing submitted; no GPU charge; no third attempt under addendum 21.
   Previous attempts/fixtures/STOPs (760388.0, 760389.0, 760390.0, 760391.0, 760392.0) and their
   local/remote directories are preserved unchanged.

## Evidence, budget, slots and next

- Evidence `reports/20261219-75-sidecar-context-rootcause/evidence/` (`SHA256SUMS` sha256
  `dcd0a64b…`): `distribution.json` `d8cdab53…` (`n=50`, per-row counts, inputs/hashes, tokenizer
  pin check), `distribution.out` `eb76eebe…`, `ctx_check.py` `4bc20aa6…`, `start_files.json`
  `6b9b51fc…`, `tokenizer_pin_check.txt` `f8fca087…`.
- **-76** addendum 10 fix and stage packet revision 3 are reported separately
  (`reports/20261219-76-addendum-10-budget-fix-and-packet.md`). **-77** pilot waits for Local -78
  delivery, Science ACCEPT and PLAN; **-68** parked; TASL-2 still unreachable at 03:07Z (SSH alias
  unresolved; `100.120.160.70:22` timeout); TASL-7 reachable, locks untouched.
- **Next:** Coordinator (and Codex if available) review of steps 1–4 and the revised pre-specification;
  only a separate card can authorize one further attempt. No workaround, fixture edit or resubmission
  is made here; the line stops.
- **Slot / branches / inherited name.** Report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused clean/detached at `cfbed1e7a` after `worktree_budget.py --check-reuse`; zero new worktrees
  and zero local branches created; pushed `HEAD:refs/heads/coord/compute` without force. Inherited
  worker-home local name `compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf`
  unchanged (pre-existing WIP preserved; dependencies live `-63` and that state).
