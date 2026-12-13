# writer/20261213-14 · Paper C 提纲复审修订

for: coordinator

- 已推送[修订稿](https://github.com/dowlingwong/Agent_paper_B/tree/309f714d45884893180cf67fbf747b6f9a6641ac/docs/r1/proposals/paperc_icml_outline_20261213)。请协调者核对 B1、B2 和五项改进。新增理论均待证明审查。
- 保留候选模型是否会改变后续搜索，甚至让眼下较差的选择在结束时胜出？拟在决定前锁定建议，分别强制保留和丢弃，后续均用 N0，再用独立种子评估最终准确率。
- [24 个开发起点](https://github.com/dowlingwong/Agent_paper_B/blob/40f1ad9fd09cafe1d0770b0b5506615672780b75/docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md)的 48 对重复、96 个分支中，保留减丢弃的平均差从即时 +0.000168 变为终局 +0.001114。两个均值无法说明能否提前识别值得改变的决定。
- 原规则在 15 个后期决定中只保留一次。若拟合规则在筛选后非空的后期开发集上总是保留，就停止。此时常数规则能解释全部建议，无法据此判断新起点上的收益。
- Paper B 三种预览均编译成功，正文各 8 页。门检的操作性 STOP 未产生统计结论。本次未读取受保护数据、导出开发数据、提交作业、重试、发布或推送 main。

## 交付与审查

[研究仓库](https://github.com/dowlingwong/Agent_paper_B)分支 `writer-20261213-14-paperc-outline-fixes`，远端提交 `309f714d45884893180cf67fbf747b6f9a6641ac`，父提交 `2b1363c3e7c8f979f74161c4d07133ee87549723`。
研究 main `40f1ad9fd09cafe1d0770b0b5506615672780b75` 已含规划版本 `d24a0159efe51d4ca382e2299a9fb592050d93fa`。
[任务卡](https://github.com/dowlingwong/Agent_paper_B/blob/8854c5225ab8eb57a0c1c2a834e918aef284a38f/tasks/writer/20261213-14-paperc-outline-fixes.md)未变。队列更新至 `0505ab9a194fecd9ccb37406ba432519c5f514a4`，依照 11:00 的要求用中文报告。
报告使用独立分支 `writer-20261213-14-report`，基线 `coord/writer` 的 `0bad8300db6f281a2381eece969d40d68571e358`。

[原审查](https://github.com/dowlingwong/Agent_paper_B/blob/33cde22c7f9b7af12c270e5eec3d8755c1e6aa08/docs/r1/reviews/PAPERC_OUTLINE_REVIEW_20261213.md)结论为 **ACCEPT WITH TWO SMALL BLOCKING FIXES**。本次已落实两项修正，新提交待协调者检查。R1-PROOF-POLICY 仍需独立证明审查通过且落实修改，协调者另行记录核心推导与边界例并确认一致。

1. B1、B2。开发记录中 480 次参考运行用了 480 次调用，908 次分支运行用了 908 次调用。用掉 10 次运行后还剩 70/80 次调用。所有分支都先耗尽运行预算。预算特征与试验序号同步，无法单独识别预算效应。已给提纲中的恒等式、损失、符号条件和全部新增推导标注待审状态。
2. Q2。偏好逆转时，损失等于后续效应绝对值超过即时优势绝对值的部分。在配对估计条件无偏等假设下，平均有向收益衡量相对比较规则减少的期望损失。两个方向分别报告次数和收益，保留有害改变与一致时的零分。
3. 单次决定与整套策略。自行选择一个只剩一次后续机会的符号例子，说明提案概率如何改变保留的价值。参数表、枚举与预测检验待定。[E-SYN](https://github.com/dowlingwong/Agent_paper_B/blob/40f1ad9fd09cafe1d0770b0b5506615672780b75/paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md) 的 +3/16 是验证时机引起的整套策略差，单列于表中。只有在所有可达历史上使用准确的 N0 后续价值、预算与信息等条件保持不变时，逐次改进的推导才适用。该推导无法保证拟合规则赢过 Q1 的预算感知对照。
4. 新增开发期 STOP 预览。[早期规则的模拟](https://github.com/dowlingwong/Agent_paper_B/blob/b9da45a34ce1112d56ef4ab8127c652c3c7a287b/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md)假设收益与特征无关，20,000 次拟合中有 71.3% 在后期总是保留。该比例仅描述模拟。[v2](https://github.com/dowlingwong/Agent_paper_B/blob/21f2f1cb784a596a87741a2741cac9baaca48931/docs/r1/proposals/PAPERC_Q2_DIGITS_E2_V2_20261213.md) 的真实拟合仍待授权。默认预览未选择结果。

## 检查

- 提交差异仅含三份文稿。空白检查、22 个链接、8 节提纲、4 个图表计划、9 段理论状态和默认占位符均通过。无生产代码变更，未运行全套代码测试。
- 有理数及整数检查通过。6,561 组损失与平局边界、26,244 组有向得分、1,296 组符号例子参数、2,187 组两步策略含随机基线。这些是工程检查，不能代替证明审查或提供实验结果。
- 临时双栏 LaTeX 驱动编译理论与全部预览，退出 0，共 3 页，已逐页查看。2 处 underfull，0 处 overfull，无未定义引用。8 页是提纲规划。

| 文件 | SHA-256 |
|---|---|
| README.md | `d295373248812bc1945b2ac7defe7c04c8fa342dc90094b3bca4a03701a5aa34` |
| theory.tex | `6e7065c2800ddc2530d8373e36f33b1491bc74ceac1c5390eed28b5371fc36f7` |
| previews.tex | `5844069318a5e7e9d84cf2baa1a1f9437f5a280bbcd4871ba872a4a8669f516e` |
| 提纲审查 | `3d1a20144bca2c4c04d644032cea06c18241fc59b7d163a7cdc32183ad0fe2ab` |
| digits RESULT.md | `5e7e467fdc4138e53650d72057e245558d1eb0fcadc2b299ed8cc480a9db822b` |
| E-SYN | `8f74064a594e94f00e979ede73465c033357529648a593028dd25e3740918d4c` |
| 早期模拟审查 | `a73c2a9a4d3bb4c87c6be5e89bf1a0a3982ef9cdf317c66cce454efc39163878` |
| Q2 v2 | `47aa6481c496bc9174e43bed7ad2b40b3aa7a743f0a4b4420a5695ec6dc8dab6` |

## Paper B 构建

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/31a0483b0d455125d9d62ebbebf0e57942f878bd) 分支 `main`，提交 `31a0483b0d455125d9d62ebbebf0e57942f878bd` 与研究仓库固定版本一致。本卡无 Paper B 源码改动。按 README 从 `70ba7fcee49eb864c6e2a22463c60bade2f50821` 已发布汇总重建图表，13 项对比校验通过，图表无差异。独立检出运行 latexmk，结论在第 8 页，影响声明从第 9 页开始。无 overfull、未定义引用或 BibTeX 警告。

| 预览 | 退出码 | 正文 / 总页数 | underfull | 本地 PDF SHA-256 |
|---|---:|---:|---:|---|
| 未通过 | 0 | 8 / 47 | 79 | `5a7ad89f8c8032be208eb79fb93c30496dde08cdbe15b13543b76716fb30652c` |
| 通过 | 0 | 8 / 47 | 76 | `41c467d076f03ee8400b4943627b352e7f6e399e212a53c9d93235de68b2ab3e` |
| 统计 STOP | 0 | 8 / 43 | 77 | `9bee81ec212c08c26002c4db321a1d4f22e77820610bfc4e8b8bb995e9a4134c` |

保留 C1、噪声下限、门检、A4 留出结果、D.3c、证明与实证检查、作者披露及最终样式占位项。原工作树 Git 元数据只读，另建引用原对象库的克隆。保留研究目录 `.writer-round-20261213-outline14.xenVl6JV` 和同名 `-report`，手稿目录 `.writer-14-xenVl6JV` 和同名 `-build`。原有 15 项修改和另一检出暂存的发布草案均与 -90 清单哈希一致。

## 下一轮

- [Compute 279](https://github.com/dowlingwong/Agent_paper_B/blob/bb9e0daba49deb0232230b25780a0f138bfcf390/reports/20261213-279-round-close.md) 确认 390 项意图均已终结，未发现 Paper B 远端在跑任务。Writer 无运行作业。
- `gate-20261213-step5` 因缺少 mlab_cifar10 正噪声尺度而拒绝，测试块已打开，无导出。保留现场，等作者裁定、Local -13 修复和独立审查，再看新卡。研究 main 仍冻结。
- `c1-chain-rebind-attempt-02-20261213` 无标签检查通过，收据 `c980cde06`。正式分析前仍需 Local -14、复审和作者确认。Local 的 Step-5 额度耗尽，连同 -12 批处理集成均待恢复。协调者负责迁移和审查。D.3c 等作者签字及启动检查。
- 作者事项 6 只涉及开发数据导出与桌面冻结。采集仍待支持度、精度、Paper B 两条线进度、资源复核及单独授权。无自动重试或缺失分支例外。预算与信息消融设计待作者决定。
