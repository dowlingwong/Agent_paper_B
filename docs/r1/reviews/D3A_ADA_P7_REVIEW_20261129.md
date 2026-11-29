# Independent review — D.3a Ada P7 result (compute/20261129-06, R1-D3A-ADA)

**Verdict: ACCEPTED WITH MINORS.**

The P7 result itself is sound: the worker gate is **PASS** at 46/276 = 16.6667 % against the
18.53 % stage STOP, the 23.00 % harness-only figure is correctly presented as a declared
sensitivity and not as the stage denominator, the 21,697 MiB peak and the 32 min 13 s server span
are correct, all ten section-6 sha256 values verify, the four branch-asset prefixes verify, and the
manifest/observed/server_argv carry the frozen flags, card 7 UUID, lease and both seeds. The
defects below are record-identity, citation and capture-hygiene defects; none changes a reported
value or the gate decision. Two of them (MINOR-1 and MINOR-2) are material and must be fixed before
this record is cited or folded into revision 7.

## Scope

The P7 item only: seven rule arms (`A0`, `A0R`, `A1`, `A2`, `FIXR3`, `EGATE`, `LADDER`) on
`openml_climate` at seeds 6301 and 6302 on the RTX 6000 Ada card 7, the exact frozen revision-6
server settings, no G6 audit, the worker gate against 18.53 %, and peaks/per-arm times; plus the
setup sections 1–5, the branch assets `p7/*.py` and `p7/*.sh`, and the setup pins. I did not have
host access and did not rerun the Ada workload. I recomputed from the committed captures and
checked the pins against this worktree.

Reviewed record: `docs/r1/reports/d3a_ada_20261129/ENVIRONMENT.md` §6 and
`docs/r1/reports/d3a_ada_20261129/p7/result/`, tip `ef1e9881` on
`origin/compute-d3a-ada-20261129` (parent `630defb7`). Card:
`origin/coord/coordinator:tasks/compute/20261129-06-d3a-ada-setup-p7.md`. PLAN row `R1-D3A-ADA`
at `5169a72c` (`docs/r1/PLAN.md:1808`). Review worktree: a fresh branch
`compute-d3a-ada-p7-review-20261129` created at `ef1e9881`; the reviewed record was not edited.

## Independently recomputed

### Worker gate

Source: `p7/result/worker_gate.json` (`bac3ccbb…`, verified). The record states 14 campaigns,
276 trials, 230 successful, 46 failed, 15 skips, 0 runtime errors, 0 unadmitted errors, all 46
failures `invalid_config`, and PASS at 16.6667 %.

| Quantity | Record | Recomputed |
|---|---:|---:|
| Campaigns complete | 14/14 | **14/14** (all `status=complete`, all `worker_gate=PASS`) |
| Trials | 276 | **276** (sum of `rows[].trials`) |
| Successful | 230 | **230** |
| Failed | 46 | **46** |
| Skips | 15 | **15** (A0R 4, A1 1, A2 10) |
| Runtime errors | 0 | **0** |
| Unadmitted runtime errors | 0 | **0** |
| Prechecks | 0 | **0** |
| Failure categories | all 46 `invalid_config` | **all 46 `invalid_config`; no other category** |
| Failure rate | 16.6667 % | **46/276 = 0.16666666666666666** |
| Stage STOP | 18.53 % | **0.1853; 0.166666… ≤ 0.1853 → PASS** |
| Harness-only sensitivity | 46/200 = 23.00 % | **46/200 = 0.23, above 0.1853, sensitivity only** |

The record and the JSON's `worker` block agree. The gate's PASS rule in `p7/worker_gate.py` is
`failed/trials <= 0.1853` together with all-campaign-complete, at least one finite-metric success
per campaign, and zero unadmitted runtime errors; all hold. The 23.00 % harness-only figure is
explicitly labelled "(sensitivity only, as declared)" and the JSON note says "Sensitivity only; the
declared stage denominator pools replicate runs." It is not used as the stage denominator. That is
correct.

Per-arm totals over the two seeds (record vs recomputed from the 14 rows):

| Arm | Wall s (record / recomputed) | Success (record / recomputed) | Failures | Skips | LLM calls |
|---|---|---|---:|---:|---:|
| A0 | 337.0 / **337.027443** | 29/40 / **29/40** | 11 | 0 | 40 |
| A0R | 355.3 / **355.340842** | 29/40 / **29/40** | 11 | 4 | 44 |
| A1 | 312.2 / **312.191552** | 30/40 / **30/40** | 10 | 1 | 41 |
| A2 | 372.8 / **372.789607** | 29/40 / **29/40** | 11 | 10 | 50 |
| FIXR3 | 132.3 / **132.336182** | 36/36 / **36/36** | 0 | 0 | 14 |
| EGATE | 114.3 / **114.253564** | 40/40 / **40/40** | 0 | 0 | 6 |
| LADDER | 300.3 / **300.304458** | 37/40 / **37/40** | 3 | 0 | 40 |

Every cell matches at the recorded precision. Note that the skip counts are on top of the trials
(the gate excludes control-plane skips from `trials`), so e.g. A0R is 29 successful + 11 failed = 40
trials, plus 4 skips. The record's column layout implies this; it is consistent with the JSON.

### Peak GPU memory and server span

Source: `p7/result/gpu_samples.csv` (`78c7fa88…`, 830 timestamped samples, 2026-11-29T02:07:20Z to
02:40:53Z). Each sample is one timestamp followed by the eight per-card segments (index, util %,
used MiB, free MiB, then the sampler's power draw and temperature) and the compute-app list. Card 7
is the segment beginning `7,`. Parsing that segment on every line:

- Maximum used: **21,697 MiB at 2026-11-29T02:14:10Z**, with **26,735 MiB free** on that sample.
  The record's 21,697 MiB used and 26,735 MiB free are correct.
- The same 21,697/26,735 point recurs; the minimum free over card 7 is also 26,735 MiB.
- Attempt 1 (before 02:08:35Z) has only four card-7 samples and peaks at 21,509 MiB; the reported
  21,697 MiB is from attempt 2.

Source: `p7/result/run-b.log` (`b5ab55b9…`) and `p7/result/run.status` (`ec6c912b…`). The server was
ready at `2026-11-29T02:08:41Z` and seed 6302 ended rc 0 at `02:40:54Z`: **32 min 13 s**
(0.5369 h, the record's "about 0.54 GPU-h"). Correct.

### Section-6 hashes and run-copy hashes

All ten hashes in the section-6 table were recomputed over the committed bytes; **10/10 match**:

| File | Recomputed |
|---|---|
| `worker_gate.json` | `bac3ccbb655ccc2e82a1a658f294d6d142ea703b8960f3aa636390f3017a9ee9` |
| `worker_gate.stdout` | `daa6da58cbe4e543b9b4f1261a85609e8d1b7ab53aacb609db3b333d90d24d74` |
| `manifest.json` | `e7ddc274b5353fc38ce1dfc413da8ef7f542dadfb3ff3fb221530d5cd77a09dd` |
| `observed.json` | `c38dede48b91abcddcb89d29720a4a7ee6c00d60934db7884103c82b111d5cba` |
| `run-b.log` | `b5ab55b977fcb677475e56b7cafe0f5ee83cb598c3c4dc50b3dfca3167df9e88` |
| `run-s6301.log` | `54a357edf32e11614a751421e10e76ebe612ce42215359610d4f04e726004315` |
| `run-s6302.log` | `c000ebc594e8cf9eef4a87d1320159e1b84009651599dd150cb73e75677e2cde` |
| `run.status` | `ec6c912b3f39a162b548bc0a50a4910558e029e18fd6bc0fa9bc60a5536a5bea` |
| `gpu_samples.csv` | `78c7fa88f6aa8a26731d58977daf4643c4520073d4a6977a0aed6e6704b68e35` |
| `server_argv.txt` | `f90b91107717e6953d0d748f8e04e8bd9e72d7a71fb7fe6285d0ffb5bf72b1a4` |

The four stated run-copy prefixes match the branch files exactly: `run_p7_ada.sh`
`8d3343afa5a5a828f6a070b656606d6f23c427b13dde7799f9726f8d0cee9a1d`, `worker_gate.py`
`a154c7744804d54604ddbb8ae8dd9bc4cfb5815a275b5a5e957f71e9393dd1df`, `make_manifest.py`
`695bf3a37e5d3435ec0c5fe33cee869ade4b3f3fd0c14122b0d08e3ed3f55f01`, `make_observed.py`
`ffdc616a65da0c3b5129f00e5b35a7fe0159a4dc22456996b04ec624faea3d17`. The run-side copies
themselves are not in the record, so the equality claim is verified only on the branch side
(MINOR-13).

The two embedded `smoke.json` records at the end of `run-s6301.log` and `run-s6302.log` also pass
their own `record_sha256` check (`4b065d1a…` and `0ed81d30…`), so those JSON records are intact.

### Settings, card UUID/lease, seeds, no G6 audit

- `manifest.json` `route.server_argv` contains `-ngl 999 -c 32768 -np 1 --jinja`,
  `--chat-template-kwargs {"enable_thinking":false}`, `--cache-type-k q8_0`,
  `--cache-type-v q8_0`, `--no-webui`; `server_argv.txt` is the shell-quoted form of the same
  array. The four frozen server flags are present.
- Card UUID `GPU-3719bd35-06de-4674-7c7a-e56136fed589` is in the manifest and observed; `gpu.txt`
  row 7 has that UUID, 49,140 MiB and driver 545.23.08; `run-b.log` takes
  `/data1/zli538/r1_locks/gpu7.lock`; `observed.json` has `lease: true` and
  `lease_path: .../gpu7.lock`; `gpu_samples.csv` at 02:08:41Z lists the server PID 608916 against
  that UUID.
- Seeds: `run-b.log` records `smoke_start seed=6301` and `smoke_start seed=6302`; the two run logs
  end with `seed: 6301` / `seed: 6302`. The manifest has no seed field (MINOR-14), but the seeds are
  unambiguous in the captures.
- No G6 audit: `run_p7_ada.sh` invokes only `d3_smoke_engineering run`; it has no `audit` call, and
  the result has no audit output. The committed `run-s6301.log`/`run-s6302.log` contain no audit
  rows. However, the embedded `design_note` still says "the task card asks for ... a G6 audit" and
  the embedded `task` is `compute/20261127-27`, the old card (MINOR-11). No audit was run, but the
  record should say so explicitly and annotate the stale note.

## Findings

### MINOR-1 (material, record identity) — the run/attempt identifiers are wrong and collide

§5 labels attempt 1 `d3a-p7-ada-20261129-a` and attempt 2 `d3a-p7-ada-20261129-b`; §6 labels the
whole result run `d3a-p7-ada-20261129-b`. The captures say otherwise:

- `run-b.log`: `smoke_start seed=6301 rid=d3a-p7-ada-20261129-a` and
  `smoke_start seed=6302 rid=d3a-p7-ada-20261129-b`.
- `run-s6301.log` ends with `"run_id": "d3a-p7-ada-20261129-a", "seed": 6301`;
  `run-s6302.log` ends with `"run_id": "d3a-p7-ada-20261129-b", "seed": 6302`.

So `-a` and `-b` are the two per-seed run IDs of attempt 2, not attempt 1 and attempt 2. The
successful seed 6301 reuses the same `-a` label that §5 assigns to the failed attempt 1. The
captures also show the cross-attempt residue: `run.status` is

```
seed 6301 rc 1
seed 6301 rc 0
seed 6302 rc 0
```

and `gpu_samples.csv` contains four attempt-1 samples (02:07:20–02:07:27Z, card 7 peaking at
21,509 MiB) followed by a 68 s gap to attempt 2 at 02:08:35Z. `run_p7_ada.sh` truncates
`status.log` at start but not `run.status`, and appends to `gpu_samples.csv`, so the attempt-1
`rc 1` and samples remain in the result. The record does not disclose this. The measured values are
unaffected (the 21,697 MiB peak is from attempt 2), but the run identity is misstated and the two
attempts are not cleanly separated. Required: state the two per-seed run IDs, relabel the attempts
(e.g. attempt 1 = failed `-a` seed 6301, attempt 2 = successful `-a`/`-b`), and either remove the
attempt-1 residue from the committed `run.status`/`gpu_samples.csv` or annotate it.

### MINOR-2 (material, required evidence) — `cache_prompt false` is asserted but not captured, and the citation is false

§6 says "`cache_prompt` false (`result/server_argv.txt` sha256 `f90b9110…`)". `server_argv.txt`
contains no `cache_prompt` (it is a per-request OpenAI-compatible parameter, not a llama-server
flag), and `manifest.json` has no `cache_prompt` field. The value is consistent with the pinned
harness: at `9bb41680`, `Manifest.proposer_id()` is `llamacpp/gemma4_31b`, and the harness resolves
the `llamacpp` provider to `llamacpp_cache_prompt()`, whose default is `False` unless
`LLAMACPP_CACHE_PROMPT` is set true. `run_p7_ada.sh` does not unset `LLAMACPP_CACHE_PROMPT` and the
captures do not record that environment variable or any request body/`llm_call` event. So the
setting is almost certainly false, but the record does not evidence it and its cited file cannot
evidence it. Required: cite the harness pin/default and show `LLAMACPP_CACHE_PROMPT` unset, or add
a captured request/`llm_call` event showing `cache_prompt: false` on every call.

### MINOR-3 — the Exit row names the wrong file and pairs the wrong hash

§6: "`worker_gate_rc=0`, `done` (`result/status.log` sha256 `ec6c912b…`)". There is no
`result/status.log`; the file is `result/run.status`, and `ec6c912b…` is its hash. The
`worker_gate_rc=0` and `done` lines are in `result/run-b.log` (`b5ab55b9…`), not in `run.status`.
Required: cite `run-b.log` for the exit lines and `run.status` for the three `seed ... rc ...`
lines.

### MINOR-4 — `gpu_samples.csv` is a mixed-attempt capture and has no header

The file includes the four attempt-1 samples and the 68 s gap (MINOR-1). The reported peak is
correct because attempt 1 peaks lower, but the file is not an attempt-2-only capture. The file also
has no header; the sampler query in `run_p7_ada.sh` is
`index,utilization.gpu,memory.used,memory.free,power.draw,temperature.gpu`, so the fifth and sixth
values are power draw and temperature (e.g. 279.64 W, 65 °C), not temperature then power. This does
not affect the used/free fields, but a reader following the card's "temp, power" description would
misread them. Required: add a header or a README line and disclose the attempt boundary.

### MINOR-5 — stale branch-asset text

`run_p7_ada.sh`'s header still says "One RTX 6000 Ada card (card 2)" while the script uses
`GPU_INDEX=7`, `GPU_UUID=GPU-3719bd35…` and `LEASE=.../gpu7.lock`. `worker_gate.py`'s module
docstring still says "the D.3 pre-declaration §10 limit of 12.99 %" while
`FAILURE_RATE_LIMIT = 0.1853` and the JSON uses 0.1853. Both are comments only; fix them so the
assets do not contradict the record.

### MINOR-6 — setup claims not supported by the committed captures

The five pin hashes in §1 all match the repository bytes (pre-declaration `a3026628…`, G2 constants
`4f5f686b…`, noise `3d12ce05…`, P3 split `b5967dd7…`, design source `0d696535…`), and the
interpreter (`python.txt`, `pins.txt`), packages (`packages.txt`), llama-server version
(`llama_version.txt`), `$ORIGIN` RUNPATH (`rpath.txt`), host CPU/RAM/`/data1`, and setup card 2
identity/emptiness (`gpu.txt`, `gpu_apps.txt`) are supported. The following are narrative only; no
committed capture supports them:

- `uid 1008` for `zli538` (host.txt shows the user name only).
- the setup lease `/data1/zli538/r1_locks/gpu2.lock` (only the record names it) and the CPU lease
  `cpus-64-79.lock` (the path is in the manifest/script, but no lock capture is committed). The P7
  `gpu7.lock` itself is captured by `run-b.log`.
- `MemoryMax=20G` / `MemorySwapMax=0` (the run log's "Running scope as unit" shows a systemd scope,
  not its limits).
- the sparse checkout of `r1`, `sweep2`, `results/r1/noise`, and the four pinned docs.
- `ldd llama-server` resolving every `libllama*`/`libggml*` inside `bin/` (no `ldd` capture; only
  `rpath.txt` = `$ORIGIN`).
- the `patchelf` edit itself (only the resulting `$ORIGIN` is captured).
- the `uv pip install --target` build of the audit tree (only the resulting shim hash is asserted).
- `langchain-openai` 1.7.3 (no installed-package or version capture; `packages.txt` lists only the
  four audited packages).
- the GGUF source revision `619aca7589c72be65dd968de8602ad23d68b5c14` and, in particular, the
  statement "sha256 in `captures/pins.txt`". `pins.txt` has no GGUF/model line. The manifest does
  carry `proposer.model_sha256 = 2959c1b0…`, which matches the card's pinned GGUF, so the value is
  recoverable from `manifest.json`, but the §1 pointer is wrong.
- the `openml_climate` data-cache staging (`work/data_cache`).
- attempt 1's `ImportError` message and the `p7_20261129/attempt-1-env-failure/` directory. The
  `run.status` `rc 1` and the four attempt-1 GPU samples corroborate that an attempt failed, but
  the stated error and the preserved directory are not in the record.

Required: add captures for the load-bearing items (GGUF hash/source, `ldd`, `langchain-openai`,
leases, `LLAMACPP_CACHE_PROMPT`, attempt-1 log) or mark the rest explicitly as narrative/unverified.

### MINOR-7 — "four pinned files" but five are listed

§1 says "The four pinned files hash exactly as revision 6 records" and then lists five rows
(pre-declaration, G2 constants, noise, P3 split, design source); §2 correctly says "all five hashes
above". Fix "four" to "five" (or say "the five pins").

### MINOR-8 — §2's "card 2 is the manifest UUID" is stale relative to the committed manifest

The committed `p7/result/manifest.json` pins card 7
(`GPU-3719bd35-06de-4674-7c7a-e56136fed589`), not card 2 (`GPU-f439cca8…`). The check was made at
setup time against the setup manifest, which the P7 move replaced (commit `630defb7` changed
`make_manifest.py` from the card-2 UUID to the card-7 UUID). The record should say that the setup
check was against the setup-time card 2 manifest and that the committed P7 manifest pins card 7; as
written, a reader cannot reproduce the check from the committed manifest.

### MINOR-9 — "only paths moved" is inaccurate

§1's server-argv row says "the reviewed revision 6 argv, only paths moved", but the argv also adds
`--host 127.0.0.1 --port 8095 --no-webui`; the prior production-route record calls `--no-webui` the
accepted P7 exact-runtime addition. These do not affect the frozen model/cache flags, but the
"only paths moved" description is false. State the operational additions explicitly.

### MINOR-10 — the engineering-only statement is overbroad

The header says "No campaign, chunk, label, test or evaluation value was read", and §6's last
sentence repeats it. The record itself reports 14 engineering campaigns and 276 trials, and the run
logs contain worker `val_auc`/`val_acc` metrics. The intended claim is presumably "no *production*
campaign/chunk record and no *test or held-out evaluation* value"; as written, it is contradicted
by the record's own §6 and by the training/validation reads needed to run the smoke. Reword it to
the production/test scope.

### MINOR-11 — stale task/design note in the committed run records

Both `run-s6301.log` and `run-s6302.log` end with `"task": "compute/20261127-27"` and a
`design_note` that says "the task card asks for one instance per arm and a G6 audit". The current
card is `compute/20261129-06` and says **no G6 audit**. No audit was executed, so the result is not
contaminated, but the capture contradicts the card and the record does not reconcile it. Add a
sentence stating "no G6 audit was run" and annotate the embedded stale fields, or regenerate the
records with the current task/note.

### MINOR-12 — §4 points at `p7/manifest.json`, which is not in the branch

§4 says "`p7/manifest.json` is the Ada-route campaign manifest"; the committed file is
`p7/result/manifest.json`. The run-root path existed on Ada, but a branch reader cannot open
`p7/manifest.json`. Use the committed path or say "run-root `p7/manifest.json`, committed as
`p7/result/manifest.json`".

### MINOR-13 — run-copy equality and "only manifest/observed differ" are not captured

The four stated prefixes match the branch files, but the Ada run copies are not in the record, so
"Run copies on Ada match the branch assets" and "the generated `manifest.json` and `observed.json`
are the only files that differ" cannot be independently checked. The `manifest_sha256` in the run
logs is `e7ddc274…`, identical to the committed result manifest, which is consistent with the
claim, but there is no run-copy manifest/diff capture. Either add the run-side `sha256sum` output
or mark the claim as operator-asserted.

### MINOR-14 — the manifest does not carry the P7 seeds

The seeds are passed on the command line (`run_p7_ada.sh`) and captured in `run-b.log`/the run
records, but `manifest.json` has no seed field and `observed.json`/`server_argv.txt` do not either.
The record's seeds are verifiable from the logs, so this is traceability only; a seed field or a
sentence naming the log source would make the manifest self-contained.

## What must change

1. Fix the run identity (MINOR-1): state the two per-seed run IDs (`-a` = 6301, `-b` = 6302), do not
   call the whole result `-b`, and disclose or remove the attempt-1 `rc 1` and the four attempt-1
   GPU samples. A one-line "attempt 1 residue" note is enough if the captures are kept.
2. Evidence `cache_prompt false` (MINOR-2): cite the pinned harness's `llamacpp` default and show
   `LLAMACPP_CACHE_PROMPT` unset, or add a request/`llm_call` capture; correct the
   `server_argv.txt` citation.
3. Correct the Exit row (MINOR-3), the `gpu_samples.csv` header/attempt note (MINOR-4), the stale
   asset comments (MINOR-5), the "four" pin count (MINOR-7), the card-2 manifest-UUID wording
   (MINOR-8), the "only paths moved" wording (MINOR-9), the engineering-only scope (MINOR-10), the
   stale task/design note and explicit no-G6 statement (MINOR-11), and the §4 path (MINOR-12).
4. For the setup claims (MINOR-6), add captures for the load-bearing items (GGUF hash/source,
   `ldd`, `langchain-openai`, leases, `LLAMACPP_CACHE_PROMPT`, attempt-1 log) and mark the rest as
   narrative; fix the GGUF pointer to `pins.txt`.
5. Reconcile the run-copy claim (MINOR-13) and the seed traceability (MINOR-14).

No rerun is required for the gate, peak, span, per-arm table or hashes: those are correct as
recorded. The corrections are record-level.

## Checks run

```
git fetch origin --prune
git worktree add .worktrees/d3a-ada-p7-review origin/main
git checkout -b compute-d3a-ada-p7-review-20261129 ef1e9881

# card and PLAN
git show origin/coord/coordinator:tasks/compute/20261129-06-d3a-ada-setup-p7.md
git show 5169a72c:docs/r1/PLAN.md | grep -n R1-D3A-ADA

# gate (from worker_gate.json)
python3 - <<'PY'
import json
j = json.load(open('docs/r1/reports/d3a_ada_20261129/p7/result/worker_gate.json'))
rows = j['rows']
t = {k: sum(r[k] for r in rows)
     for k in ('trials','successful','failed','skips','runtime_errors',
               'unadmitted_runtime_errors','prechecks')}
print(len(rows), t, t['failed']/t['trials'])
print(j['worker']['failures_by_category'], j['worker']['harness_only'])
PY
# -> 14 {'trials': 276, 'successful': 230, 'failed': 46, 'skips': 15,
#        'runtime_errors': 0, 'unadmitted_runtime_errors': 0, 'prechecks': 0}
#    0.16666666666666666
# -> {'invalid_config': 46}
#    {'trials': 200, 'failures': 46, 'failure_rate': 0.23,
#     'above_limit': True, 'note': 'Sensitivity only; ...'}

# peak and span (card 7 = eighth segment)
python3 - <<'PY'
from datetime import datetime
p = 'docs/r1/reports/d3a_ada_20261129/p7/result/gpu_samples.csv'
best = None
for line in open(p):
    seg = [s for s in line.strip().split(';') if s.strip().startswith('7,')][0]
    f = [x.strip() for x in seg.split(',')]
    row = (int(f[2]), int(f[3]), line.split(',')[0])
    best = row if best is None or row[0] > best[0] else best
print(best)
print(datetime.fromisoformat('2026-11-29T02:40:54') -
      datetime.fromisoformat('2026-11-29T02:08:41'))
PY
# -> (21697, 26735, '2026-11-29T02:14:10Z')
# -> 0:32:13

# hashes (section 6, assets)
shasum -a 256 docs/r1/reports/d3a_ada_20261129/p7/result/*
shasum -a 256 docs/r1/reports/d3a_ada_20261129/p7/*.py docs/r1/reports/d3a_ada_20261129/p7/*.sh
# -> 10/10 result hashes and 4/4 asset digests match the record

# setup pins
shasum -a 256 docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md \
  docs/r1/reports/d3_g2_20261127/d3_constants.json \
  results/r1/noise/D28_REPAIR_20261027/summary.json \
  r1/c3/splits/c3_p3_split_v1.json \
  docs/r1/proposals/d3_design_20261126/D3_G1_G6_DESIGN_REV6_LAUNCHERS_20261126.md
# -> all five match §1

# cache_prompt evidence (in the harness checkout, not this repository)
cd /Users/wongdowling/Documents/agent_paper_B-workers/harness_pin
git grep -n cache_prompt 9bb416805175149eb87b71f28d77530572aa4bce -- '*.py'
# -> llamacpp provider defaults False; LLAMACPP_CACHE_PROMPT opt-in
```

## Unverified / not independently checkable

- The Ada host itself was not accessed; all recomputation is from the committed captures.
- The raw `runs.jsonl`, per-trial `run.log`s and campaign `summary.json`s are not in the record, so
  the 46 `invalid_config` classifications, the 15 control-plane skips and the per-arm wall/LLM
  counts are verified only against the derived `worker_gate.json`, not against raw trial records.
  The task asks for the gate to be recomputed from that JSON, so this is an accepted evidence
  boundary, not a finding; it does mean the classifier's individual labels cannot be re-derived
  from this repository.
- The Ada run copies of the four scripts, the model file, the `ldd` output and the
  `langchain-openai` installation were not available; see MINOR-6 and MINOR-13.
- The `p7/result/gpu_samples.csv` power/temperature columns were not used for the peak; only the
  used/free MiB fields were.
