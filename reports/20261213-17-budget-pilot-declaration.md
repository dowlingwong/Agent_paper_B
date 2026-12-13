# writer/20261213-17 · 预算试点启动声明草案

for: coordinator

1. [未签署草案](https://github.com/dowlingwong/Agent_paper_B/blob/101c6855ff65207dc8ee303c6238f5a189e655c7/docs/r1/authorizations/paper_b_budget_pilot_20261213.md)已推送。请先安排独立复审。当前只获准估价，approved 仍为 false。
2. 预算从 5 次增至 40 次时，Kev 相对拟合阈值的收益如何变化仍无实测。拟用 56 个独立开发起点核算成本、调用上限和所需样本量，不得据此主张效果。
3. 每个起点四次重置，配对比较 F 与 S。七批共 224 次搜索，最多 5,040 次训练尝试、17,920 次调用和 4,480 次审计拟合。设备总开销硬上限 65 GPU 小时。
4. 若 F40 有至少 12 个起点用尽调用仍未完成 40 次训练，停止并重做设计。若未来需要超过 560 个起点则推迟。未预留资源或种子、启动作业、读取受保护数据、修改签署文件或发布 main。
5. Local -15 和 Compute 需补齐 19 处绑定并验证可行性。待新一轮 Tier E 接受、作者签署和协调者发布专用 PLAN 条目后方可按执行卡启动。

## 交付和测试

- [Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B)，分支 writer-20261213-17-budget-pilot-draft，基线 9ba9d52deac8ae33849ecb316875fbcff9be4f1e，提交 101c6855ff65207dc8ee303c6238f5a189e655c7。草案 SHA-256 为 5bf580b5a750338f2e814fd607eee5db62aae2fd2479c86f77e08a2f19c80007。报告从 coord/writer 的 819dbbd9aa364dac2ff2234f3684d6aa5b2f0470 单独建立。
- [任务卡](https://github.com/dowlingwong/Agent_paper_B/blob/8cc44a1281f8306579cc4db7b58653ce56f49e23/tasks/writer/20261213-17-budget-pilot-declaration.md)，R1-B-BUDGET-PILOT-COSTING。设计 v1.1 修订 24dea8d209cf81d662d3fdaac9dc77304d8d93f6，SHA-256 为 9fa61d84e1c976c38e37336c1b8cba644e5cfc4397424bb747c70a5b5b9381d5。既往审查 77d052a4 仅覆盖设计。**本稿自检通过，独立审查待安排**。
- 核对相对链接、未签状态、设计、批处理规程、rev 7、D.3b、模型、常数和样本量锚点哈希。批量、分臂、触发点、GPU 小时算术和 git diff --check 通过。按全部调用每次 11.56 秒与全部预测每次 1 秒分别为 57.54 和 2.49 GPU 小时，不能保证加上部署等仍在限额内。
- 用 Python 3.11 和 SciPy 1.11.1，从 [D.3a](https://github.com/dowlingwong/Agent_paper_B/blob/9ba9d52deac8ae33849ecb316875fbcff9be4f1e/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json) 未舍入 LADDER 减 A2 任务标准差重算。ν = 15.425005，上限系数 1.202602，双侧非中心 t 在 k = 80 的 U 临界值 6.62254228。参考情景 A = 5.3534 只有 k = 80 达标。未据此确定实际样本量。只提交 Markdown，未运行生产套件。
- 自行拟定随机顺序的实现说明、核查表和建议条文。PCG64 独立分流、零重试、同阶段自动补位等均待审签。Local 实现独立启动器、四次复核扣费、三次余额拒绝、清单、审计和恢复测试。Compute 负责设备、隔离、配额上界、监视与收据。任何一处绑定缺失都不能开跑。分析和下一阶段需另批。
- 本项未改手稿。沿用 [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/59608011e73f7484e94457663963de493cc86f20) 分支 writer-20261213-16-d3-posthoc 提交 59608011e73f7484e94457663963de493cc86f20 的本轮编译记录。未通过与通过均成功，正文各 8 页，全文各 49 页。统计 STOP 为 8/45 页。门槛、C1、噪声下限、A4、D.3c、证明、披露及样式等保留，预算变化的效果未测。
- Compute -11 新导出已出现。下一项返回 -16 第 3 项，先核查导出与 v2 规格的一致性。
