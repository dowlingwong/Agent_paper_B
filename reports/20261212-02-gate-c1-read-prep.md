# local/20261212-02 — gate-read execution plan and full-C1 binding STOP

for: coordinator

**Task ID.** `local/20261212-02`, P0 preparation for the single primary gate read and full C1; no real read.

**Base SHA.** `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821`.

**Deliverable branch.** `local-20261212-02-gate-read-prep` @ `cc27302671d83bd8e6fde7ea0e3687c641b026cf`, pushed.

**Queue read.** `origin/coord/coordinator` `82a70c15aaf338971aaa022b46e800fcdcd698b0`; `origin/coord/local` `83c63de2020ad24e2e41ca4be04e86d4d93870df`; `origin/coord/compute` `6049ebfb65e37d7b6179a95cffe6d10124b684f0`.

## Result (five lines)

- The gate lane has an exact staged-input → published step-5 → three one-write captures → published step-6 → utility plan, with receipt/artifact pins, checkout rules, STOP rules and printing limits.
- Full C1 is **BLOCKED** three ways: current main's `c1_rates` dependency map differs from the signed chain receipt (`audit`, `dataset`, `release`); `_assert_sweep2_builder` requires the signed sweep-2 `dataset.py` bytes that current main lacks; and the historical chain checkout's release grammar does not match the current T0/T1 rows.
- No C1 statistic was run. Only omission/STOP is currently executable; the recommended remedy is a reviewed builder-restoring C1 checkout plus a new label-free chain receipt and author CONFIRM row.
- Focused synthetic guards: **36 passed, 0 skipped, 0 failed**. Matched full `r1/tests`: base **94 failed / 5,597 passed / 179 skipped / 28 errors** → tip **94 failed / 5,605 passed / 179 skipped / 28 errors**; all **122 FAILED/ERROR IDs identical**, zero new/missing.
- Independent worker-routed review: **FINAL VERDICT: ACCEPTED** at `398e0962bb12dbe13b6b5fe85b5fd121cf2a8791`; coordinator tier-E review is routed and pending. Later commits add only the accepted review record and invoke the documented builder-byte verification helper.

## Deliverables

- `docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md`
- `r1/tests/test_gate_c1_read_prep.py`
- `docs/r1/reports/gate_c1_read_prep_20261212/` (reproduction README, three values-free C1 probes, focused log)
- `docs/r1/reviews/C3_GATE_C1_READ_PLAN_INDEPENDENT_REVIEW_20261212.md`

No production code changed. The 11 files pinned by `R1-G5-TAILS-CODE-PIN-SUPERSESSION` were not edited.
No real table, label, evaluation, receipt partition, gate statistic, C1 rate, host job, lease or model
run was touched.

## Tests and review

- Focused lane: Python 3.11.5 / NumPy 2.4.4 / SciPy 1.17.1 / pytest 7.4.0, fresh TMPDIR,
  one-thread BLAS/OpenMP, harness `9bb41680` test root: **36 passed, 0 skipped**.
- Coverage: missing receipt; wrong receipt hash before partition open; missing C1 pinned receipt;
  second C1 output write; C1 dependency-code drift; sweep-2 builder match/drift; gate second capture;
  missing gate release row; substituted gate input; committed gate/PLAN pin drift; unpublished
  execution-head dependency drift.
- Independent reviewer `gate-c1-plan-reviewer` independently reran the focused lane and all three
  values-free probes. Round 1 requested the third C1 blocker and evidence fixes; round 2 requested
  exact probe reproduction and remedy-authority wording; round 3 accepted with no remaining minors.
- Full-suite evidence: job `bash-0fd60617eded465b`, same command/environment, serial, fresh TMPDIR,
  LightGBM absent. Base log SHA-256 `1c4ec9bd7b4353effc7a13fbdfe315fb4948546bb8196e888d9bd1942884957b`;
  tip log SHA-256 `124d75a6193be148fa6afc67fb69037c4ec295e2d29e8229b9a19fe0d21ed992`;
  FAILED/ERROR-ID list SHA-256 `3fd561487a3bce9c1ad924afcf05d6eb139629c463bdc3940795363c92b8fe05`.
  The committed summary and exact ID list are under `docs/r1/reports/gate_c1_read_prep_20261212/`.
  All commits after the suite's code/test tip are documentation-only; `r1/c3` and `r1/tests` are
  unchanged.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Base main | `70ba7fcee49eb864c6e2a22463c60bade2f50821` |
| Test-only commit | `179b225e724a78fdd52ce8908dd18680397d25e6` |
| Plan/probe commit | `8e918ec1e87bdc59945b9fb56f96f6288c0b138c` |
| Review-minor commit | `398e0962bb12dbe13b6b5fe85b5fd121cf2a8791` |
| Review-record commit | `0c3641e2d8ac1ceba8865225ecf9d768af1ff875` |
| Full-suite evidence commit | `cc27302671d83bd8e6fde7ea0e3687c641b026cf` |
| Final branch tip | `cc27302671d83bd8e6fde7ea0e3687c641b026cf` |
| Gate v3.1 | `a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23` |
| Effective builder | `0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e` |
| Release step | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| C1 unit 5 | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` |
| Signed chain receipt | `c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02` |
| Signed chain binding | `d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f` |
| Corrected release record | `c8d4a6e87d78dd336815d55a995bd0314054becf` |
| Sweep1 test receipt | `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248` |
| Sweep2 test receipt | `ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be` |
| G.5 test receipt | `18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465` |
| Execution plan | `a1b9e4bac206255697af948ba17bd51b8aef2f701142108e6aeadee599930e15` |
| Synthetic guard test file | `765937cd55be4a1500dc38e6a218e10b1e062773291549a55f8dde41ecd101ec` |
| Independent review record | `2a957ec1cde8f6a8ddbfe5460acc0648e9beb35d1f92896807ba165b60dbebb8` |
| Full-suite summary | `e0c3c8c3621cb89bfb2782fcde02593afa61a6d90e06044123154aa486401ed1` |
| Full-suite FAILED/ERROR IDs | `977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f` |
| Evidence `SHA256SUMS` | `cafa125f93eecc204efd13d9e92152c14272999998e9cf897576192e40167246` |

## Jobs and duplicate check

- No live host/compute job, lease or model run was started; Local background jobs were test-only.
  The earlier matched-suite job `bash-fa4c8b0fcd484b32` was killed after the independently required
  builder-guard regression changed the tip; it is not evidence. The final matched-suite job is
  `bash-0fd60617eded465b`.
- Do not resubmit the completed release attempt-2 keys `test-release-t0-attempt2-20261212`,
  `test-release-t0-sweep2-attempt2-20261212` or `test-release-t1-g5-attempt2-20261212`.

## What happens next

1. Coordinator records the accepted tier-E review and matched full-suite evidence.
2. After the author's release-attempt-2 ruling and the one-push record landing, the coordinator may
   issue the gate execution card. The gate does not wait for C1.
3. Author must choose the C1 disposition: reviewed builder-restoring checkout plus new chain
   receipt/CONFIRM row (recommended), explicit A§7.4(4) amendment plus reviewed adapter/new unit
   row, or omission/STOP (the only currently executable disposition).
4. Publication to `main` remains with the coordinator.

**Decided alone:** kept gate and C1 lanes separate; used only synthetic/values-free probes; preserved
all pinned and signed bytes; documented the three C1 blockers instead of bypassing them; stopped the
invalidated suite and reran it after the required regression; submitted no live job.

## 给作者（简短）

Gate 读取执行计划与合成守卫测试已完成，独立审阅 **ACCEPTED**；未读任何真实测试/评估值。Full C1 发现三处绑定阻塞（依赖代码图、sweep-2 builder 字节、历史 release 语法），当前只能按遗漏/STOP 处理；建议先批准恢复签名 builder 字节的新 C1 检出、重做无标签链检查并签新 CONFIRM 行。Gate 读取不受 C1 阻塞，但仍需先完成发布记录裁定与协调者执行卡。
