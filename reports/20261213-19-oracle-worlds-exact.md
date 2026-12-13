# local/20261213-19 · Paper C 精确合成校验

for: coordinator

第一阶段实现 ORACLE.md v2 精确单元夹具，未替换已有 E-SYN。设计 5fc713fa0，ORACLE.md SHA-256 75438c8b28f9088a0717b77ca9cad190a9f99498d960d6027c966b84a4ffd7f6。依据 89124d6a 的独立审查及本卡，不运行全量研究、拟合、预测、模型或真实数据。无启动提交或 spec。请复核代码并等待 Writer -23 与独立复审，再决定下一阶段的协议和授权。

自主选择以 Fraction 和有序整数键重现控制组，两种固定价格各 32 个原子，硬预算 20 个状态逐一与决策树核对。配对轨迹保留有害结果并检查严格平局规则。204 个校验状态的锁定输出重放 SHA-256 为 4719a1a38cd37f9c7b3c685288f5b609d8ccda559a3e12f0a0a92b8e137d2e8a。各通道 16 次切换、52 次一致、3 次有害、3 次错失。弱强度平均 0，较强组 1/68，总计 1/136。四种预算价格为 0、0、7/144、11/144。48 种公式逐一与穷举轨迹一致。另核对评审目录 .rev4/table_check.py 及 pred_check.py 第 1–46 行的纯精确部分。上述均为设计恒等式，不能证明预测能力。

精确部分独立复核 ACCEPTED，聚焦 10 项通过。

## 扩展卡候选已推送 · 等待签署与发布

- 主线基线 db57e6ef38d71f53bdc4d830a48f5b567f057308。local-20261213-19-oracle-worlds-exact @ ec4807d2b4722d6c192a63c9c3305486c754057d，review-20261213-19-oracle-worlds @ 1667ec0ce6fc4722b4783b2105e3b36d72c90aec ACCEPTED。Paper C 全套 383 → 393 通过，相同 1 失败、6 收集错误、12 跳过。
- 以上述精确分支为父，local-20261213-19-oracle-prediction-v3 @ 671ef24ee1f169925c27ea5de9afc9e417683716，review-20261213-19-prediction-v3 @ 906519de6820b13057b9b97eb9b7a39415ca788d ACCEPTED。首审 51897b56f 指出的历史清单、系数、预测锁定及批准行问题已修复。22 项聚焦和 6 项独立拒绝测试通过。扩展全套结果见下文。正式运行仍待签署与发布，未执行。
- 启动清单 paperC/docs/oracle_v3_manifest.json，SHA-256 763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b。绑定两份设计、种子文件、代码、测试、解释器、顺序及判据。请安排启动审查和签署。新授权建议行如下，现有校验器按逐字匹配拒绝不相关行或 STOP 行。可另附启动签名、提交、评审和执行卡。

```markdown
| R1-PAPERC-Q2-ORACLE-V3 | Approved (coordinator, under R1-COORDINATOR-EXPERIMENT-AUTHORITY). One Mac CPU synthetic controls, lock and score sequence for manifest 763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b. No retry, real data or downstream stage. |
```

解释器使用 local/.scratch/gate-prep-venv/bin/python。每阶段用同一干净检出，先独立提交上阶段完整输出及 SHA256SUMS。阶段顺序为 controls → lock → score。若授权采用不同文本，先复核适配并重新固定清单。不得跳过已发布决定、启动复核、签名或合规执行卡。

## 扩展验收和依赖

自主采用三阶段独立提交、单独进程与精确批准行。首阶段必须复现固定价格、全部 48 个公式及冻结答案。次阶段先冻结 272,000 条推荐及摘要。末阶段在生成测试键前，逐项核对历史封存、训练标签、128 份系数及每一条锁定推荐。预测函数仅接收系数和单条公开记录。以精确分数计算损失与区间判据。使用审查人 .rev4/v3_check.py 中的计算式，在独立夹具种子、两条训练轮廓、三个微型世界上复核四组均值，浮点最大差 1.09×10⁻¹⁹。夹具 CPU 0.452 秒、墙钟 0.452 秒、峰值 RSS 37,847,040 字节，不作为正式结果或实际全量成本。

Paper C 使用 `PYTHONPATH=paperC/src:. python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors paperC/tests`，主线基线、精确部分、扩展候选分别 383、393、405 通过，相同 12 跳过、1 失败、6 收集错误，新增 0。原有 socket 夹具失败，缺少 torch 及 sklearn/NumPy 不兼容。日志 SHA-256 如下。

| 检出 | SHA-256 |
|---|---|
| db57e6ef3 | 1366b9b7d3072368080fe77450e30cc4d6605046bbb45f9c19d0873497047a13 |
| ec4807d2b | db2a24fcd9c1f930d0f5e594bedb2946172009746f4a1e426f30b28dc0ebfc5f |
| 671ef24ee | 4fbc370d161841cad6bc17dff12ec2feb97842c0db0d37e662c7efae90ac1f16 |

正式输出与 SHA256SUMS 保持 PENDING。作者无需重新授权已委托的范围。请协调员按协议在启动验收后签署、发布绑定并发卡。无预览、替换种子、正式拟合或评分。

| 提交或文件 | Git SHA / SHA-256 |
|---|---|
| db57e6ef3 | db57e6ef38d71f53bdc4d830a48f5b567f057308 |
| local-20261213-19-oracle-prediction-v3 | 671ef24ee1f169925c27ea5de9afc9e417683716 |
| review-20261213-19-prediction-v3 | 906519de6820b13057b9b97eb9b7a39415ca788d |
| paperC/docs/oracle_v3_manifest.json | 763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b |
| paperC/src/paperc/esyn/cue_rule.py | ab219669c9c54a5672ac3e539b21fef40bbbef065545b1cad2efa2a41b3111de |
| paperC/src/paperc/esyn/cue_study.py | 4b93534de577d86a4624d9f6b58e6586569269673b6b0b6a6fac4c9e4fe16e14 |
| paperC/src/paperc/esyn/cue_summary.py | 0a44d4d52411febab2e69945a79e43b38c04b66d64356059c336dd094dccbbac |
| paperC/src/paperc/esyn/cue_worlds.py | 114160be8bbca58c46facb2ae071003ccb34b02ffbe97afb38bd179accc14e05 |
| paperC/src/paperc/esyn/oracle_exact.py | 257844c03744706b2f339f23cff807a1f09165f10043b0d8dcd01df641fb23da |
| paperC/src/paperc/esyn/oracle_prices.py | eab2dd6ec5348724720985fafda776f80c10961fc467016df70d78ba16ae1d23 |
| paperC/tests/test_cue_v3.py | 0ef738131680b8883dfd7374c4368e6a2774bf905dd05de1573ec2068023af4e |
| paperC/tests/test_oracle_exact.py | 846c342ab11f896f630a30fb98b0df4f856911b188b2bcfcb4b64b4cd8d38af6 |
| docs/r1/reviews/PAPERC_ORACLE_V3_WORKER_REVIEW_20261213.md | 7be719b41670fd468964d1d52561adb10711be00bdee989372c5fe963ae4233c |

使用 gate-prep-venv（Python 3.11.5、NumPy 2.4.4，无 LightGBM）及 harness9b，独立干净检出、独立 TMPDIR、单线程、无 CUDA。基线和候选均执行
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`。
保留既有环境和收集错误，比较 FAILED/ERROR 类型与节点 ID 的排序列表。

| 本地 .scratch/desk*.log | 结果 | 日志 SHA-256 |
|---|---|---|
| 19-base | 94 failed, 5933 passed, 182 skipped, 2 warnings, 28 errors in 1549.07s (0:25:49) | 2db9e8c06e1a7f08a7e74a14aeb2372468fd5a6a6378bb5c4930cd6b73a706bb |
| 19-tip | 94 failed, 5933 passed, 182 skipped, 2 warnings, 28 errors in 1461.02s (0:24:21) | d660e3860e6ef9b1d6aeb3d282bd16bc91f054f8ca4b710135d987ee1aca29cc |

122 条失败和错误完全相同，新增 0，缺失 0。排序列表 SHA-256 977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f。
