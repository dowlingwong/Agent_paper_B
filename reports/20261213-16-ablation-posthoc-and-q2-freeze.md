# writer/20261213-16 · 同样的训练次数下，Kev 的优势还在吗

for: coordinator

1. 第 1、2 项已推送，请独立复审。复审后由协调者将八行结果按事后、描述性、未校正口径记入 canon/PAPER_B_PLAN.md §1。
2. 126 个起点上，Kev 减拟合阈值 LADDER 平均为 −0.006 个任务噪声单位，配对自助区间 [−0.187, +0.177]。不能据此判优或断言等效。
3. Tabular 上，Kev 减任务索引 A2 在第十次训练已达 +0.594，18 对全部可比。提前停止无法单独解释差距。用掉调用的速度、看到的编辑和保留决策仍混在一起。
4. 两种草稿都编译成功，正文各 8 页，全文各 49 页。统计 STOP 预览正文 8 页，全文 45 页。只增补事后附录。
5. 第 3 项待 compute/20261213-11 交付获准的 Q2 开发数据。未冻结规则、读取受保护数据、启动新队列、重试或发布 main。

## 交付和审查

- [任务卡](https://github.com/dowlingwong/Agent_paper_B/blob/8cc44a1281f8306579cc4db7b58653ce56f49e23/tasks/writer/20261213-16-ablation-posthoc-and-q2-freeze.md)，PLAN §10 13 Dec (e) R1-B-ABLATION-INVENTORY (2)(3)。规划版本 d24a0159 已发布。报告从 coord/writer 的 22f9ef1d85b13ac9559ed1cb7d5db601b10b3c22 单独建立。
- [Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B/tree/a6a87272402032c1d73248eabc89c26794c4864a/docs/r1/reports/a5_ladder_posthoc_20261213)，基线 9ba9d52deac8ae33849ecb316875fbcff9be4f1e，分支 writer-20261213-16-posthoc，提交 a6a87272402032c1d73248eabc89c26794c4864a。
- [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/59608011e73f7484e94457663963de493cc86f20)，基线 31a0483b0d455125d9d62ebbebf0e57942f878bd，分支 writer-20261213-16-d3-posthoc，提交 59608011e73f7484e94457663963de493cc86f20。
- 自检通过，**新分支独立审查待安排**。请核对抽样顺序、分母、A0 缺测、调用比率和论断边界。自行选择表格排版、展示全部任务和配对数。保留原两组登记比较，未变更研究问题或归因。只改 Markdown、CSV、LaTeX，无程序改动，未重跑全套软件测试。

## 八行配对差

在同一起点按两策略的十个共同审计种子计算最终相对起点的增益之差，除以任务噪声标准差。任务等权。两列均为逐项 95% 区间。

| 任务 | 起点数 | A5 减 LADDER | 起点配对自助法 | 配对 t 对照 |
|---|---:|---:|---:|---:|
| Digits | 18 | −0.136 | [−0.611, +0.304] | [−0.636, +0.365] |
| Breast-w | 18 | −0.014 | [−0.042, +0.011] | [−0.043, +0.015] |
| Climate | 18 | +0.065 | [−0.492, +0.627] | [−0.554, +0.684] |
| Credit approval | 18 | −0.040 | [−0.229, +0.154] | [−0.254, +0.174] |
| Ionosphere | 18 | +0.101 | [+0.001, +0.277] | [−0.075, +0.276] |
| Sonar | 18 | +0.005 | [−0.298, +0.315] | [−0.335, +0.344] |
| Tabular | 18 | −0.026 | [−0.990, +0.970] | [−1.103, +1.051] |
| Equal-task mean | 126 | −0.006 | [−0.187, +0.177] | [−0.195, +0.183] |

Ionosphere 有 6 正、6 负和 6 个零，仅自助区间排零，t 区间跨零。未做多重校正。Tabular 自助上端 0.9704915459 一次舍入为 0.970。

- 原样运行 4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d 的 docs/r1/reviews/information_ablation_review_20261213/posthoc_a5_ladder.py。NumPy 2.4.6，Generator(PCG64(2026121313)) 一次初始化。节点字典序，种子数值升序，每任务一次 rng.integers(18, size=(20000, 18))，七任务同序号平均后取线性分位数。分层 t 对照自由度 17、119。八行均与 7da6b322 的规格一致。
- 检查四臂、七任务、每任务 18 起点共 504 条唯一记录，起点、重复、版本、尺度和审计种子一致。仅用发布的 D.3a/b 表复核全部 24 行配对 Y(w) 和 32 行开销。检查点仅计双方到达者，末值含提前结束者，调用比率先逐次搜索计算再平均。A0 重复次数缺测。Tabular 上 A5 比 A2 少 225 次标记重复，规则跳过与重复可重叠。第 20 次只剩 14 对，差 +1.249，全部 18 对的末值差 +1.163。
- 三版编译退出 0。第 8 页结论，第 9 页影响声明。逐版渲染核对新增两表，位于 37–38 页，STOP 为 33–34 页。无溢出、未定义引用或过大浮动体。仍有 Underfull 提示，依次 79、76、77 条。门槛、C1、噪声下限、A4、D.3c、证明、披露及样式等未决处沿用原稿，未以预览代替结果。

## SHA-256

| 文件 | 哈希 |
|---|---|
| posthoc_a5_ladder.py | 9d9a301b17daa6b4ec5d1bc2c83669b924b5d0f9d43c78035638cc010ac2dc96 |
| D.3a r1_d3_outcome_v2.json | 85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0 |
| D.3b r1_d3_outcome_v2.json | 81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5 |
| README.md | 78780f6f87ac706fbf5bcc7725704cdc9bcb5ce90dfe6b7df714ed66ee9370c2 |
| intervals.csv | 6a36cd5f141967c4b48aa8971c1ce3e9fb241daef4266501e87f4b20ab0d286d |
| sections/appendix.tex | 7f27764a3a5010afb552bc4aebeb2eb8e6a2380d5917099132823ddb11715979 |
| sections/app_d3_posthoc.tex | 40d70868c558a1e20f899b49946e576584af37fffdf82c72cd36261a61a44a2e |
| 未通过 PDF | f28179c6951521648e9868b23492ab59258ceea8aaabf50aade6786e5970ed25 |
| 通过 PDF | a6d7310eae91f8465d0ca7294e29cf8bd29ea1d9a392bcd4d9968e5d2d6ef2cf |
| 统计 STOP PDF | 87f5b9ea6c4c9f5c68b67e056fd1c19c043336d35f220ee29f199b3a17ff051b |

## Q2 依赖

截至 coord/compute 9e6511ab6（280）未见 -11 导出。按 R1-PAPERC-Q2-DEV-FREEZE 和设计 v2 21f2f1cb，仅待 s54072–s54095 开发集到位并核验来源、字段和哈希后继续。届时逐项检查晚期动作、资格、留一稳定性、a1 恒保留停止条件、两种区间和含分支损失的全序列样本量，提交规则和哈希供复审。未申请新样本。先继续 -17。
