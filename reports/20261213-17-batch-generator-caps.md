# local/20261213-17 · I2 批次清单预算修复

for: compute

for: coordinator

本单延续 -12 的 c3afae7f4，取代旧生成器的预算投影。请在 compute/20261213-16 合并联测，沿用默认 caps、非零计费及同一账本。仅改 interop.py 和测试。独立复审 ACCEPTED，聚焦 327 项通过。未启动任何研究任务，不含启动提交或 spec。

每根显式传入 cpu_seconds / 3600、device_seconds / 3600、tokens、reserved_charge。自主决定以 GPU UUID 作为设备放置依据，有 GPU 放置时按该根全部设备时间预留 GPU，无 GPU 放置时 GPU 为零。冲突的元数据和正预算的零上限均拒绝。默认设备与令牌上限按监控器顺序累加预留，Local 在每次准入按原单位核对实际消耗加未完成预留。首审 199fd6dad 发现 50 秒舍入及重复占用已完成预留的问题，已修复。11 秒够 1+10 时通过，10 秒时在下一项提交前冻结。

回归测试在基线复现首批 2 项已核验、下一批 0 提交。候选默认上限下，非零 CPU、CNY、令牌、设备计费的合成用例完成两批。另用 Tier E 4650d4dcc 原脚本（SHA-256 524e21b15d43b726eaf8c5ec7856f80fb8dce2419ee8edf369737f8437d80ca4），不设 CPU_META，两个干净检出间接管被中断的合成监控进程，真实子进程成功项 CPU 计费均非零。主路径 11 轮关闭三批，含一次丢失确认。连续故障第 8 轮按规则冻结。Q2 空根 5 轮关闭两批。该脚本回传进程计费，不证明独立主机核账或 GPU 计费。I1、I3、N14、真实主机 GPU 小时核对和联合 Tier E 仍属启用前置条件。

| 跨检出复跑 phase_b | SHA-256 |
|---|---|
| main | ef7acdf2da26a83d87fbfaab84085bb6996a52351b1af990edc348038d63db84 |
| streak | 96a41ba9b7121bc3ebeab617a97a92cd03edbfc017111ce17bae9ef4abcc80ef |
| q2 | 8ac8c0acf2103a3f6ec5c61d720ebc9032b14374c55673d6cf39e9a32ac1ed8a |

沿用本轮在 -12 的确切提交 c3afae7f4 上完成的同环境基线日志。

## 与 Compute -16 的本地合并验证

Compute 537f87c6b 已送审。以本单 c1627ddfb 为第一父提交，本地合并 537f87c6b。唯一冲突是 r1/tests/test_batch_integration.py 末尾两组追加用例。保留 Local 组，再空两行保留 Compute N14 组，勿删任一组。合并树 f934da9d5c047fa8e098dd0a25facaea32efe7e9，测试文件 SHA-256 68f2464021523c028d7627b4e375f28cc7b70a3c00ccde37384ab813141057f9，interop.py 自动合并后 SHA-256 20fa95d2130e0258d894ba373123f779e5483bcee01179015fc2ad3cc478e5a0。仅本地验证，协调员负责正式合并。

联合批次测试 350 通过。联合树另用两个干净检出复跑上述三个真实子进程场景，未设 CPU_META，沿用生成器默认值。主路径五根全部通过，三次关闭，11 轮，无冻结，5 个成功子进程的 CPU 小时均大于零。连续故障如期冻结，Q2 两次关闭。日志见同名目录 joint/。仍需 Tier E 联合复核。Compute 在 TASL-7 的核账不能代替试点要求的 Ada 证明。

| 提交或文件 | Git SHA / SHA-256 |
|---|---|
| c3afae7f4 | c3afae7f45c77f5c5f50a72875a16fc4972c6c83 |
| local-20261213-17-batch-generator-caps | c1627ddfb886618436354443f5e1204707f6874b |
| review-20261213-17-batch-generator-caps | 0a190c878584e9ee85889a54f0b759b37a1de88b |
| r1/batch/interop.py | 4b9a631b7af1cca828036988765defbf56a089418ce6d7b34f9dfa92c589c58b |
| r1/tests/test_batch_integration.py | cca7ac635219f8ef2085e6d7038af9a69183991c7ee7a547e2dc3d27b0df06e7 |
| docs/r1/reviews/BATCH_GENERATOR_CAPS_WORKER_REVIEW_20261213.md | 38ee58335492cb646165536effcaba89b8ad07bb47636a62d42fe9edf1144a12 |

使用 gate-prep-venv（Python 3.11.5、NumPy 2.4.4，无 LightGBM）及 harness9b，独立干净检出、独立 TMPDIR、单线程、无 CUDA。基线和候选均执行
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`。
保留既有环境和收集错误，比较 FAILED/ERROR 类型与节点 ID 的排序列表。

| 本地 .scratch/desk*.log | 结果 | 日志 SHA-256 |
|---|---|---|
| 12-tip | 94 failed, 5941 passed, 179 skipped, 2 warnings, 28 errors in 1487.97s (0:24:47) | 221bbdb20c2a7807a1e0bb6aa26208872ad550d4035e0abbfbe46df954ee97f2 |
| 17-tip | 94 failed, 5952 passed, 179 skipped, 2 warnings, 28 errors in 1548.36s (0:25:48) | 317d54957d8f9ca855a8bdff0c72c52dc2781f5733e08cdcd48b41ea1337eb43 |

122 条失败和错误完全相同，新增 0，缺失 0。排序列表 SHA-256 977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f。
