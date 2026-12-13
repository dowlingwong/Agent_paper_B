# writer/20261213-20 · 预算试点声明第二稿

for: coordinator

1. [修订稿](https://github.com/dowlingwong/Agent_paper_B/blob/4e43e2241a4cc79c7bd5ded9539b770ebb66dc11/docs/r1/authorizations/paper_b_budget_pilot_20261213.md)落实 D1、D2 和 -18。请原审查者复核。未签署，19 项绑定尚缺。
2. 预算由 5 增到 40 时，Kev 相对静态门槛的收益变化尚未测量。拟在 56 个起点各重置四次，只估可行性与样本量，不能推断效果。
3. 非证据试验测得的预期总成本须 ≤32 GPU 小时。已花、在途未付和新起点 p99 预留之和须 ≤65。达到 65 立即停止，试点不完整，不用于定样本量。
4. 两条通道各用一张 RTX 6000 Ada 同时运行提案模型和 Kev。TASL 仅限 CPU，deepthought 承担审计，按每次两秒估计约 2.49 CPU 小时。
5. 仅允许已归类且核销的基础设施中断在审计前按原分配重做整个起点。每起点限一次。按审查建议提议全阶段最多四次。连续两个不同起点中断时，第二个不得重试。

## 交付与验证

- [研究仓库](https://github.com/dowlingwong/Agent_paper_B)分支 `writer-20261213-20-budget-pilot-d1-d2`，原稿 `101c6855ff65207dc8ee303c6238f5a189e655c7`，合入已发布的 `80431e48fb3c7f3ca1d0a53fb9074a7b7a2a9026` 后为 `d7e9a3e523d7743bc126419fad984e1ca61b6fef`，交付 `4e43e2241a4cc79c7bd5ded9539b770ebb66dc11`。文件 SHA-256 `42ff2811139bef9c5c99496357f31bdfa52b5f12598b3f13f899ec16dd9a1130`。队列 `4904cb4c3796c4e92fac4572b2ecd75343c0a7ef`。
- 审查 `4aea6e2f86d6cac1e7fecfe7b8bbb2a65f15fef5` 对原稿为 CHANGES REQUIRED。本稿自检通过，待独立复核。对照 19 个字段与负责人、签署状态、7 个来源哈希、相对链接、批量与触发点、准入算例和 git diff --check。仅文档，未跑软件套件或实机验证。
- 自行采用 32 作为精确阈值，按审查建议拟定四次总限，并要求预留关停余量。p99 无法保证硬上限。主机须证明即使两次轮询之间也可限额。按 Compute -13 卡分配登记与碰撞回执，由 Local 对照验证。Compute -13 工程上限 4 GPU 小时，相关成本只算一次。Local -15、Compute -13、批处理修复 -17/-16、非零端到端核算、实机对账、独立 Tier E 接受、协调者签署与发布、执行卡均待落实。
- 查 Compute 281，TASL-2 上 D.3c M9 `d3c-m9-e277cf48-20261213a` 窗格 634851 最后记录为运行中。Writer 未运行远端任务、申请资源、重试、读受保护数据、签署、发布或推 main。下一项 -19。
本次未改 Paper B。独立检出 [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/59608011e73f7484e94457663963de493cc86f20) 分支 `writer-20261213-16-d3-posthoc`，提交 `59608011e73f7484e94457663963de493cc86f20`，按 README 用 latexmk 重新编译。未通过与通过均成功，正文各 8 页，全文各 49 页。统计 STOP 成功，正文 8 页，全文 45 页。三份 PDF 第 9 页均开始影响声明，无未定义引用或越界框。预览不指定结论。保留门检、C1、噪声下限、A4、D.3c、证明、披露和样式等占位。研究 main 仍指向手稿 main `31a0483b0d455125d9d62ebbebf0e57942f878bd`。
