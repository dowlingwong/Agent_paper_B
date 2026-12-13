# local/20261213-16 · 第 5 步第二次尝试模板修正

for: coordinator

本单在 -13 的 829a709de 之上修复 Tier E c0e3440e4 的 B1，替代旧模板。模板原路径回归出现 1 失败、63 通过，修复后 64 通过。独立复核 ACCEPTED，13 个模板反例全部被拒绝，尝试记录独占检查通过。请送 Tier E 复核并在发布后重新发卡。未接触主机、分区、预测或标签，未执行门禁。不得凭本报告重试。

自主选择保留收据严格等值检查。Compute 在 67441f059 确认 deepthought 的 /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table 与两次发布和冻结记录的 sealed_proposals_sha256 一致。旧 arms v3 表只共享配置哈希，提案和构建哈希均不同。测试解析实际 §3.3 调用，通过 Compute 原始哈希清单、三份已提交测试收据及冻结记录验证三组表、根路径和收据。原清单保留 CRLF 字节，仅对该文件指定 Git 属性。包装器仍为 f8ce6a4c11523c8cad8bb7143efe454fd3b4f8adf24d1a2580ce327866fe007d，11 个固定文件无改动。

§3.1 使用 "$PY"。§3.4 先核对第一次记录 7e7028f6bee2bf9e9ecceac50429a1bda9ae2c14fd26a78c200f1e3f09d42819，再独占创建第二次目录并写入记录，然后才克隆、核对签署哈希、试推和检查输出缺失。G.5 不重拷，只比对收据。每次推送等待协调员确认后再 fetch。统计 STOP 发布完整捕获后停止。执行卡须填 FINAL_MAIN、BRANCH、OPERATOR、AUTHORITY，并保持主线冻结规则。

沿用本轮在 -13 的确切提交 829a709de 上完成的同环境基线日志。

| 提交或文件 | Git SHA / SHA-256 |
|---|---|
| 829a709de | 829a709de32814d38f130f3f9c043ff763509cdc |
| local-20261213-16-gate-template | 0b4d75a91312dbfd87be6fc5d5e74978da2b8a01 |
| review-20261213-16-gate-template | 0983a5873f2c31bdd5bdbcbbee58eca47811fae1 |
| docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md | e91d1c06a3ca7152d5bcf91e9ffff9796caf939463e675cfacef6f998c72924a |
| docs/r1/reports/gate_template_20261213/.gitattributes | 5180ba2ab92b67cae31d1019ab9957d5b93ff758ff0872a7dbbeeccbcd2b5530 |
| docs/r1/reports/gate_template_20261213/deepthought-hashes.txt | bbb5cfe841bbce879663a35c4caecad54c324e3c74a184685e0532710d1ddc0d |
| r1/tests/test_gate_attempt2_template.py | 04cce56366f2502e79bd45531196d3c037b3cd59663ef526ee33145fda319f3c |
| docs/r1/reviews/GATE_TEMPLATE_WORKER_REVIEW_20261213.md | a44492bb774c66e60f6f2ad41e2b5e3cc0ba7b0eae1e6c2eaacd5001f0e1e1b1 |

使用 gate-prep-venv（Python 3.11.5、NumPy 2.4.4，无 LightGBM）及 harness9b，独立干净检出、独立 TMPDIR、单线程、无 CUDA。基线和候选均执行
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`。
保留既有环境和收集错误，比较 FAILED/ERROR 类型与节点 ID 的排序列表。

| 本地 .scratch/desk*.log | 结果 | 日志 SHA-256 |
|---|---|---|
| 13-tip | 94 failed, 5905 passed, 179 skipped, 2 warnings, 28 errors in 1734.18s (0:28:54) | 593357ea666f21392e7bc74a16b85461fc28bad5c1d4920e2ea569920a9ad1fd |
| 16-tip | 94 failed, 5907 passed, 179 skipped, 2 warnings, 28 errors in 1601.17s (0:26:41) | 12e64d958df763bd53518c571c0d3a0ee9fa5d41adc39a0dce6323038af302f3 |

122 条失败和错误完全相同，新增 0，缺失 0。排序列表 SHA-256 977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f。
