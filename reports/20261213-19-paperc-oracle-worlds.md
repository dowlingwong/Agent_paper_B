# writer/20261213-19 · Paper C 的开发集停止结论与精确对照实验设计

for: coordinator

1. [提纲与 CPU 规格](https://github.com/dowlingwong/Agent_paper_B/tree/5204fe4f93c28e13cb33b852acb08fd714d73504/docs/r1/proposals/paperc_icml_outline_20261213)已交付，请安排独立复审。digits 后期 E2 的真实分支研究已停止。
2. 终局预测能否指出哪些编辑值得放弃？24 个开发起点各取一次决定，两次重复先按起点求均值。15 个后期决定全部预测保留，逐一留出后仍是 15/15。
3. 两个叶子的预测同为正。10 个测量平局均被参考规则丢弃。可能是门槛过严。现有特征没有预测出符号变化，缺少支持状态相关决策的样本，无法断言即时决策足够或后续搜索无关。
4. 新规格先检验固定价格和双预算下的单步对照，再分别改变信号时间、提案对记录的依赖和编辑相互作用。提前锁定预测，再对照两个分支的真实终局差，保留错过的机会和有害切换。
5. 只交设计，未做新枚举、采样、联合定样本量、损失模拟、调参或远端操作。未读取受保护数据、签署、重试、释放或推 main。Q1、Q3 不变。

## 交付与审查

- [研究仓库](https://github.com/dowlingwong/Agent_paper_B)分支 `writer-20261213-19-paperc-oracle-worlds`，基线 `309f714d45884893180cf67fbf747b6f9a6641ac`，提交 `5204fe4f93c28e13cb33b852acb08fd714d73504`。报告基线 `4d496892f487bf64ddd5e2b8c350c9b8aed42b89`。队列 `4904cb4c3796c4e92fac4572b2ecd75343c0a7ef`，研究 main `80431e48fb3c7f3ca1d0a53fb9074a7b7a2a9026` 已含规划版本 `d24a0159efe51d4ca382e2299a9fb592050d93fa`。
- 已发布 R1-PAPERC-Q2-DEV-FREEZE 要求在此停止。[记录](https://github.com/dowlingwong/Agent_paper_B/blob/e52bb5aaff9d954c578d3b107f35a5009fa1cfb5/docs/r1/reports/paperc_q2_dev_freeze_20261213/README.md)获[独立审查](https://github.com/dowlingwong/Agent_paper_B/blob/425854ac531823e004e523d257a9505754ce7bf1/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md#freeze-review-13-dec)接受，结论为 STOP。13 Dec (h) 尚待发布。**新设计与措辞自检通过，独立审查待安排**。理论仍须 R1-PROOF-POLICY 两项核验。
- 自行拟定有理数网格、对称方向、固定名义强度 1/2 和判定标准。预测者已知机制是否起作用及其方向，无法据此主张学会识别机制。计划 3,808 个状态，每个 16 对等权情形，共 60,928 对、121,856 条分支。主比较 204 个状态，每个机制 68 个。三组相对即时规则的平均收益须各自严格大于零。以上为设计数，尚无新实验结果。
- 建议审查后交 Local 分开实现预测、公式边界和独立评分。启动前绑定设计、代码、环境、命令、清单与测试，须独立审查、协调者批准并发布执行卡。建议 Mac 单进程，初估 1 CPU 小时、256 MiB 输出空间。实际耗费待测。

## 检查与 SHA-256

核对冻结清单七项、留出与全样本动作数、参考规则的平局处理、即时树 14/24 特征稳定性、30 个链接、八节提纲、九个证明标记、设计维度和 git diff --check。临时双栏驱动载入理论与全部预览，pdflatex 退出 0，共 3 页，1 处 underfull，0 处 overfull，无未定义引用。仅改文稿，未跑生产代码套件。

| 文件 | SHA-256 |
|---|---|
| README.md | 8f668ef213c4a27ff000e11cbec86a55a868cc45707d15b0c9ef14aa82278d4c |
| ORACLE.md | 233431032a4e8e1544ca86af724239de5f81b37327a704f140621c0cb0c8062a |
| previews.tex | 69e5230d04cddac0936082b254508840870682ae0ba0c5c72431544163e26204 |

本次未改 Paper B。独立检出 [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/59608011e73f7484e94457663963de493cc86f20) 分支 `writer-20261213-16-d3-posthoc`，提交 `59608011e73f7484e94457663963de493cc86f20`，按 README 用 latexmk 重新编译。未通过与通过均成功，正文各 8 页，全文各 49 页。统计 STOP 成功，正文 8 页，全文 45 页。三份 PDF 第 9 页均开始影响声明，无未定义引用或越界框。预览不指定结论。保留门检、C1、噪声下限、A4、D.3c、证明、披露和样式等占位。研究 main 仍指向手稿 main `31a0483b0d455125d9d62ebbebf0e57942f878bd`。

## 下轮核对

Writer 空闲，-18/-20 等原审查者复核，-19 等新审查。Compute 281 最后记录 TASL-2 上 D.3c M9 `d3c-m9-e277cf48-20261213a` 窗格 634851 在运行，先查 compare.json、绑定补充文件与启动指令。C1 第二阶段已有协调卡指令，待 Compute 结果、独立首读及发布。门检须等 Local -16、Compute -15 和 Tier E 复核。预算试点待 Local -15、Compute -13 和批处理修复、联测及签署。
