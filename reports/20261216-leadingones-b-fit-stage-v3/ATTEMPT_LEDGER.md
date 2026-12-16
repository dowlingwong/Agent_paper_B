# Attempt ledger and provenance · LeadingOnes B fit

Answers the v3 ruling (ESCALATE): author authority, full Git pins, attempts, charges and live reservations.

## Author authority

**GIVEN on 16 December 2026, about 10:32 CET, in the Coordinator session 76a2b79d.** Verbatim:

> 批准 LeadingOnes B 在 deepthought2 上按照 v3 manifest（70a1c238…）追加一次串行 CPU 正式拟合尝试，零重试，其他科学条件、种子、预算和数据访问限制全部不变。保留 v2 失败记录。请补齐 Science 要求的授权与来源核验，通过后直接执行。本次批准不包含验证评分或数据释放。

Translation by the Coordinator: "I approve one additional formal serial CPU fit attempt of LeadingOnes B on deepthought2 under the v3 manifest (70a1c238…), zero retries; all other scientific conditions, seeds, budgets and data-access limits unchanged. Keep the v2 failure record. Complete the authorization and provenance check that Science asked for and execute directly once it passes. This approval does not include validation scoring or data release."

**Reading by the Coordinator.**
- Cumulative allowance: two attempts. One is spent (v2), one is open and bound to manifest `70a1c23886e43001c2cf972d494655fa1dfff479e2ef5904ab7d2696a6943839`. Zero retries: if it fails for any reason, the fit stops again.
- "Data release" is excluded. The manifest allows four files to be published. To stay inside the narrow reading, only `prediction-receipt.json`, `SHA256SUMS` and `attempt-01.terminal.json` are committed after the run. They fix the digest of the forecasts before any validation number exists. `screen.jsonl` (3,072 forecast rows) stays sealed on the host until the author says that its publication is covered. This publishes less than the manifest allows and changes nothing in the run.
- Scoring, validation gains, maps, price tags and labels stay closed.

## Full pins

All six digests recomputed from the named commits on 16 December, 10:37 CET: equal.

| Record | Commit | Path | SHA-256 |
|---|---|---|---|
| Linux host packet | `b12ad787ef188cac236b7a5186dcd1902bc394da` | `reports/20261216-03-leadingones-linux-packet.md` | `41e6ddf7abf3ef8ae1ef3bf563863d710c6be4319d348fe327fba89a75f3d099` |
| allowance and seed record | `b12ad787ef188cac236b7a5186dcd1902bc394da` | `reports/20261216-03-leadingones/REMAINING_ALLOWANCE_AND_SEEDS.md` | `776deca835d7bef7be313ee9627fa809c715895dbde7d72a1c7e450a5830b658` |
| v2 stop report | `8abd22ddf2d71be38c95fa3ded007e31dea25dc1` | `reports/20261216-07-leadingones-fit-stop.md` | `10a88ba95b5ea965e8f760c2d0db3556c74f238f172774444952a20b51b5deda` |
| v2 manifest (spent) | `1cc2cc015d98e23082a5ea9f99943cec0944f246` | `reports/20261216-leadingones-b-fit-stage-v2/manifest.json` | `6ee1dc7974b30c4262c57aa5d5c1591dbb433121c0f5d4a9d99c727aaff121c2` |
| v3 manifest (requested) | `1fa31f19f767f6f243e794ccb1658000ba0112a2` | `reports/20261216-leadingones-b-fit-stage-v3/manifest.json` | `70a1c23886e43001c2cf972d494655fa1dfff479e2ef5904ab7d2696a6943839` |
| v3 operator | `1fa31f19f767f6f243e794ccb1658000ba0112a2` | `reports/20261216-leadingones-b-fit-stage-v3/operator_fit.py.txt` | `807e0adc0e63af121624f67b1323b5bd43cccfe467144c4559e2a2cbe8e240bc` |

## Attempts and charges

| Manifest | Started | Result | CPU seconds | Bytes of study data | Offers, fits, forecasts |
|---|---|---|---:|---:|---|
| v1 `c03aa758…` | never | retired after REVISE | 0 | 0 | none |
| v2 `6ee1dc79…` | 2026-12-16T04:00:09Z | FAILED at the runtime check, rc 1 | 0.9306 | 0 | none |
| v3 `70a1c238…` | 2026-12-16T10:22:05Z | **DONE**, rc 0, ended 10:24:27Z; max RSS 258 MiB | 103.0389 | 56,679,790 written | 2,621,440 offers, 32 refits, 3,072 forecast rows |

Operator starts with `PAPERB_ADMISSION_ONLY=1` (20) and runtime readings (21) are admission checks. They return before any directory, offer or fit exists and are not attempts. GPU, model calls and money: zero.

## Live state on deepthought2, 2026-12-16T09:35:46Z

- Quota size 214,748,364,800 B, available 37,157,339,136 B, required 7,516,192,768 B.
- No directory exists for v3. The v2 directory still holds exactly `attempt-01.intent.json` (215 B) and `attempt-01.terminal.json` (294 B, mode 0400): status FAILED, "runtime drift", 0 bytes of study data.
- Interpreter digest c27397da5541f67655be462e128ca3d3eb6e0a8eb0d39036896c9042529f4304, equal to the manifest.
- No fit process. One project job runs, `pbc-20261216-12-glide-cpu-scoring` (M1 model scoring, 48 of 128 threads, output on `/ceph`, outside this quota). It shares no file, environment or lane with the fit.
- Reservations on this quota: 1 GiB for unrelated reports, 1 GiB peak for this fit, 5 GiB margin. No other project job holds one.

## Outcome of v3 (Coordinator check, 11:32 CET)

- One start, terminal status DONE, error null. Both attempts of the cumulative allowance are now spent.
- On the host: `SHA256SUMS` verifies all four files; terminal record 64ae78779d8a0e9b16bc8edcd1d66a5b6ffb8ad51ba51a83363731c7b66f5b6d; directory 0500, files 0400. The v2 directory is unchanged.
- The three committed files hold digests, counts, runtime and seed metadata only; their bytes equal the host digests. Task commit 28f2cecbd50195abb66afbd009ab38f17d4429da, merged to main as `218bf1daaad0fb51d788d930e55b1c5b5d7558af` (2026-12-16T11:31:50+01:00). This fixes the forecast digest 5bf09989987052c7ae74354943d090cce645a067422fa387b814cf214f02fb27 before any validation number.
- `screen.jsonl`, `training.jsonl` and `fits.jsonl` were hashed, not read. No validation gain, map, tag or score was computed. The result of the comparison is unknown.
- Scoring and publication of `screen.jsonl` are NOT authorized.
