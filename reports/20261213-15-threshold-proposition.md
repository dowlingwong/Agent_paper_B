# writer/20261213-15 · 固定保留阈值会损失多少收益

for: coordinator

1. 已推送[验证和设计稿](https://github.com/dowlingwong/Agent_paper_B/tree/18891b41b9cadf6f34ef82a5187a0e1d81920a46/docs/r1/proposals/threshold_proposition_20261213)。请安排独立复审。下文列出 Local 转交前已通过审查的另一份工作，两份结果不能合并计数。
2. 两个规则执行同一次训练，看到相同结果。手稿的高斯例子中，改用最优阈值每次执行增加 0.24303 单位期望收益，上界 0.28209。另一个例子中上界达到实际损失的 36 倍。
3. 先提交并推送容差与误差标准，再运行 151 组各 50 万次模拟。149 组模型内检查、1 组全惰性边界和 1 组失配压力测试均符合预期。观测偏高 2 单位时，沿用原阈值反而损失 0.02230。
4. A2 的任务先验固定，但控制器还按编辑类型取噪声尺度。七项任务中五项有两种不同配置。建议单列真正固定的任务阈值。真实数据检验仅为草案，未运行。
5. Paper B 未改动。未通过、通过和统计 STOP 三种预览正文均 8 页。未读受保护数据、提交远端作业、重试、释放分区、改变证明状态或推送 main。

## 交付与审查范围

- [研究仓库](https://github.com/dowlingwong/Agent_paper_B)分支 `writer-20261213-15-threshold-proposition`，远端提交 `18891b41b9cadf6f34ef82a5187a0e1d81920a46`，基线 `99abe5f2c309c5a2f41f7604e8aff69c9e60ed0a`。规划版本 `d24a0159efe51d4ca382e2299a9fb592050d93fa` 已纳入 main。按[任务卡](https://github.com/dowlingwong/Agent_paper_B/blob/54d0277261e03af9903a2d8279b580db62a886ba/tasks/writer/20261213-15-threshold-proposition.md)执行。报告分支 `writer-20261213-15-report` 从 `coord/writer` 的 `9a3364e2bc2b230d0f3c67b3cfcb45ea179a336a` 建立。
- 本次自检通过，**新分支独立审查待安排**。请核对条件分布、方差与单位、零权重、蒙特卡洛标准误、A2 与固定阈值的区别，以及留出检验的分组与解释。正式 R1-PROOF-POLICY 独立检查、落实修改、协调者另行记录核心推导和边界例、可解释的留出证据均仍需完成。保留附录状态。
- 转交前的 `local-20261213-04-threshold-proposition` 已有提交 `6e82a785c1b4507d6db3c836b0f3eddc8b06b34d`，未在当时的 coord/local 找到对应交付报告。[独立复审](https://github.com/dowlingwong/Agent_paper_B/blob/e6076a8b41ed1bb759899331384f6f849325b703/docs/r1/reviews/THRESHOLD_GAP_INDEPENDENT_REVIEW_20261213.md)结论 **ACCEPTED** 仅覆盖 Local 的修订。核验其已存结果，重合的零损失例完全一致，偏移例的积分差小于 1e−16。两套方案使用相同日期种子输入，不能当作独立重复。建议保留 Local 审查记录，另审本次扩展，避免重复派单。
- 自行决定采用全因子网格、按类型独立随机流、条件二阶矩计算标准误及有偏观测反例。未改动签署条件。新比较、预算和授权由作者决定。[设计稿](https://github.com/dowlingwong/Agent_paper_B/blob/18891b41b9cadf6f34ef82a5187a0e1d81920a46/docs/r1/proposals/threshold_proposition_20261213/DESIGN.md)建议先审仅元数据清点的范围，上限一 CPU 小时。拟合和分析另审。

## 验证结果与解释

[先验冻结](https://github.com/dowlingwong/Agent_paper_B/commit/0dc21bcbc31e38d59cdfb9d2da7ae8ff6204b39f) → 实现 `b5372d31384842fad5356855252651160ff92a1f` → 全部结果 `f2bfa9c7f4e5073fd30903414c50f8b4e02542e5`。Mac CPU，Python 3.11.5、NumPy 1.24.3、SciPy 1.11.1。共 7,550 万次合成抽样，未运行真实模型。

- 逐项核对积分、带符号的收益差、现有 rules.py 实现和解析界。49 组零损失均精确为零。理论值与模拟均值最多相差 2.848 个标准误，预定容差为 6 个标准误加 1e−11。第 96、104、120、145 组样本均值超过上界，均在抽样误差内。第 44、45、145 组不足以靠模拟辨别正损失。积分未发现越界。
- 74 组分解全部通过，包括不等权混合和全零权重。两组平均上界同为 0.070524，一组只有中心偏移，另一组只有阈值分散，精确损失分别为 0.062399 和 0.045182。上界大小无法保证收益排序。未发现附录等式的符号或系数错误。过度平滑也可能改变中心和权重，不能只凭分散程度推断收益空间。
- 新方案拟在获准的 Sweep 2 训练起点按整组交叉拟合并锁定三分位点，用开发起点做探索性检查。用同一观测计算两种保留决定，行动相同时计零，按起点和任务加权。高分组减低分组的实际收益差若区间全负，反驳方向预测。若跨零则未决。正梯度仍可能伴随两组均亏损。当前无独立留出结论。
- 直接测试 `r1/tests/test_c3_rules.py` 18 项通过。另用 erfc 核对 151 行解析值，用两两差分核对 74 行加权方差，用相邻浮点数核对严格阈值。29 个相对链接、Git 差异空白检查通过。

| 文件 | SHA-256 |
|---|---|
| FREEZE.md | `410e37cf7d75293e8fd53404dcabc28069f39e00faea23045bbc9aa479860f66` |
| validate.py | `a699ec07d3e0611bc26e8a8dd0cfe5a75e27df6b49340ebe300bfa8efbd47179` |
| output/types.csv | `bce512c64f56cee034598e3a030a04dff0df937004abd0dd5639772aa3daabca` |
| output/groups.csv | `31a30bcb815ebc655a4524288e6ec210e5c2c0f2cd5b6a42512298346e13d565` |
| README.md | `6661bcfd8bac3093a2db78a527f3a1a8a32982ab9aa75e2f13ab6d18a843f07b` |
| DESIGN.md | `57dc69faa75598987455e07fcf0b247ccd51407b394c0ae6d02a7962206d8f6a` |
| r1/c3/rules.py | `308926c98a95b9d11e975b3ff7188d5d226d5f56ff61bd0d19bd2fbaf8f97c90` |
| G2 开发常量 | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| Local 已存 known_truth.json | `e68228b322a2eee1e707431482ffd54323c05469106e5f8bfbc4118ee9d1471b` |
| Local 复审 | `2883d71ad2d7d4c947712b6c671ed2c275e56ddf853dd80f62e2bd3285567b78` |

## 手稿核对

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/31a0483b0d455125d9d62ebbebf0e57942f878bd) 分支 `main`，提交 `31a0483b0d455125d9d62ebbebf0e57942f878bd`，与研究仓库的 papers/manuscript 一致。独立检出，按 README 用 latexmk 编译。三种预览的结论均在第 8 页，影响声明从第 9 页开始。无 overfull、未定义引用或 BibTeX 警告。保留门检、C1、噪声下限、A4 留出、D.3c、证明与实证、作者披露和最终样式占位项。

| 预览 | 退出码 | 正文 / 总页数 | underfull | 本地 PDF SHA-256 |
|---|---:|---:|---:|---|
| 未通过 | 0 | 8 / 47 | 79 | `7ea54f70fe2017776b0b8f981a6473697ed7e55a51fbd5a9de049d07e604eae8` |
| 通过 | 0 | 8 / 47 | 76 | `6069714c52247f6ea6c4efb22906769f59ab54834c08fdc3b34bcea68b0ca0c5` |
| 统计 STOP | 0 | 8 / 43 | 77 | `091be349716028ec936618e124ab0eed40307d0056e3e0ecaa275897706cfbc9` |

研究主工作树的共享 Git 元数据不可写。使用工作树内独立克隆并直接拉取 origin，保留原有 15 项修改和另一检出暂存的发布草案，逐项核验与 -90 清单哈希一致。保留研究目录 `.writer-round-20261213-threshold.lJ8DQR6K`、同名前缀的基线和对照检出、日志及报告目录。保留手稿检出 `.writer-15-lJ8DQR6K` 及同名构建目录。

## 全套测试与下一步

两套完整测试使用独立干净检出，命令为 Anaconda Python 3.11.5 下的 `python -m pytest -q r1/tests --continue-on-collection-errors --tb=no -p no:cacheprovider`。基线 `99abe5f2c` 与代码及输出提交 `f2bfa9c7f`，此后仅加 README.md 和 DESIGN.md。两边均退出 1，4,495 通过、139 失败、200 跳过、188 错误、2 警告。327 个失败与错误编号完全相同。首轮独立克隆未自动找到相邻 harness，80 个文件收集失败。保留首轮日志及全部失败。

补测用 `AR_HARNESS_ROOT` 指向 `harness9b`（`9bb416805175149eb87b71f28d77530572aa4bce`），Local 记录的 gate-prep-venv，在独立检出对比基线与最终提交 `18891b41b`。完整收集各 6,181 项，编号一致，另有 3 个文件因 NumPy 兼容性或缺少 torch 无法加载。按首轮所有失败与错误所在文件补测，其中两个 release 文件只补测对应的失败编号。不同轮次有重叠，不能相加。

- 另用本机 hupdate 环境检查两个需要 torch 的文件及规则测试，基线和最终版各 193 通过。NumPy 兼容问题涉及的 test_c3_theory_diagnostics.py 在 Anaconda 环境下基线与代码版各 28 通过。均为本机 CPU 测试。
- 首轮基线、代码日志 SHA-256 分别为 `ab300e49b1b720d0c0d8342f653d20ed5d287f8805e5645e91061d6a6fde0398`、`4fbd21be721c7b469970b107e6aa701dee7b07467a9aeff8b5bd246298ceb020`。按 FAILED/ERROR 和测试编号排序后共同摘要为 `fbead28c87eb80d6940ddf7bef5db9567c5a9ed3c73ab7d0bfea24924790ea8e`。
- 补测清单 SHA-256 为 `eaa17247e1fffa87b16d8497cd2babdf3c4f88aebdc5ac05c04ac16cd0588d33`。两边完整收集编号 SHA-256 均为 `2ecd454c2608f64b1d273f4a4d8eb23e143f747c1038ef811bffdcbf986670bc`。

- 补测两边均退出 1，2,250 通过、87 失败、61 跳过、27 错误、2 警告。114 个失败与错误编号完全相同，摘要 `e278e1c11f559c30161e33326485f1000e1ce231b900a53c2af842ccff646d80`。基线和最终版日志 SHA-256 分别为 `3e7d99dd68d1a9afacb1806ad22980edb297448a87f8bf5129e92e6730c40478`、`0e6e1df6bba1fead1f88de234fb598b66663d4d6f1e394d84b118def10790ffe`。两轮均无新增及消失的失败和错误。测试完成，请协调者送审。

## 下一轮

- 队列 `8cc44a1281f8306579cc4db7b58653ce56f49e23`。[Compute 280](https://github.com/dowlingwong/Agent_paper_B/blob/9e6511ab670c2cd4abd0ee7e216a0deb7fc728f3/reports/20261213-280-round-close.md) 当时确认 390 项意图全部终结，无 Paper B 远端在跑作业。Writer 未提交服务器任务。
- `gate-20261213-step5` 操作性 STOP 保留现场。作者已确认第 2 次尝试条件（main `58d7ad3a5`）。等待 Local -13 修复通过协调者 tier-E 复核及新执行卡。一次读取规则继续生效，再遇拒绝即停。当前没有统计结论。
- 作者已签署 R1-C1-CHAIN-REBIND（main `473b203c6`）。`compute/20261213-09` 先在 `63824c96` 用 `c1-chain-rebind-attempt-02-20261213` 收据 `c980cde06` 做无值演练。正式执行还需协调者另行放行。Local -12 批处理集成由 Local 和协调者跟进。
- main 9ba9d52de 已签 D.3c 工程烟测，等待 5060e41b 启动审查、夹具和启动附录。预算仅批成本估算。Q2 开发导出和信息消融清点已批，分派给 Compute -11、-12。Writer 继续 -16、-17。协调者负责审查、迁移和 main 发布。
