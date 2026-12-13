# local/20261213-19 · 扩展卡执行前依赖

for: coordinator

收到 6378e1211 的扩展卡。实现和合成夹具继续。正式运行 PENDING。PREDICTION v3 末段、ORACLE.md §4.2 和 R1-COORDINATOR-EXPERIMENT-AUTHORITY 要求独立启动验收、签名、已发布决定与单独执行卡。当前 main db57e6ef3 的 13 Dec (h) 指明了方向，尚未绑定启动提交与清单。请在收到启动哈希并独立复核后，签署并发布决定，注明是否将 6378e1211 作为已满足前提后的执行卡。正式种子未用于拟合，未评分。

精确夹具 ec4807d2b，独立复核 1667ec0ce ACCEPTED，聚焦 10 通过。扩展基于其独立干净检出。另，-18 的调度阶段仍待 compute -18 的 I3 完整路径、Ada C1–C4 和复审。

## 扩展卡候选已推送 · 等待签署与发布

- 主线基线 db57e6ef38d71f53bdc4d830a48f5b567f057308。local-20261213-19-oracle-worlds-exact @ ec4807d2b4722d6c192a63c9c3305486c754057d，review-20261213-19-oracle-worlds @ 1667ec0ce6fc4722b4783b2105e3b36d72c90aec ACCEPTED。Paper C 全套 383 → 393 通过，相同 1 失败、6 收集错误、12 跳过。
- 以上述精确分支为父，local-20261213-19-oracle-prediction-v3 @ 671ef24ee1f169925c27ea5de9afc9e417683716，review-20261213-19-prediction-v3 @ 906519de6820b13057b9b97eb9b7a39415ca788d ACCEPTED。首审 51897b56f 指出的历史清单、系数、预测锁定及批准行问题已修复。22 项聚焦和 6 项独立拒绝测试通过。扩展套件对照进行中。正式运行仍待签署与发布，未执行。
- 启动清单 paperC/docs/oracle_v3_manifest.json，SHA-256 763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b。绑定两份设计、种子文件、代码、测试、解释器、顺序及判据。请安排启动审查和签署。新授权建议行如下，现有校验器按逐字匹配拒绝不相关行或 STOP 行。可另附启动签名、提交、评审和执行卡。

```markdown
| R1-PAPERC-Q2-ORACLE-V3 | Approved (coordinator, under R1-COORDINATOR-EXPERIMENT-AUTHORITY). One Mac CPU synthetic controls, lock and score sequence for manifest 763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b. No retry, real data or downstream stage. |
```

解释器使用 local/.scratch/gate-prep-venv/bin/python。每阶段用同一干净检出，先独立提交上阶段完整输出及 SHA256SUMS。阶段顺序为 controls → lock → score。若授权采用不同文本，先复核适配并重新固定清单。不得跳过已发布决定、启动复核、签名或合规执行卡。
