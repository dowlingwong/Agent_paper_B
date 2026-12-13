# local/20261213-14 · C1 替代收据与待签条款

for: coordinator

- 已把 Compute 的 attempt-02 收据合入独立侧分支，草案 §4 给出完整 PLAN 行，保留 approved: false。
- 576/576 个活动、10,011 条提案、963 条保留提案与 attempt-06 一致。两项读取声明均为 false。
- 288 个账本仅归一化检出提交号，逐项核对后全部一致。十项代码哈希与执行树一致，仅 release.py 和 audit.py 相对旧收据有变动。
- 独立初审要求更正评估种子及核验时点。修订后 ACCEPTED。未访问主机、分区或执行统计。
- Tier E 20694d3e 确认证据，要求修改行文。已原样采用 §6，独立复核 ACCEPTED。等作者签署，侧分支不得合入 main。

| 项目 | 提交或 SHA-256 |
|---|---|
| -11 基线 | 8ec46e23a790ad02f1298abe3339c2dbe602bb4b |
| local-20261213-14-c1-rebind-row-final | 085e1db76a1b5b46b1cb107adebff7236518cfc9 |
| review-20261213-14-c1-rebind-row | 31e6a40f8b63ffe9751128c1476b4a5f681349b4 |
| 独立评审记录 | d4285df297f011e5d2fed4e5c2b3a94b06203faf63fa722b3fbfa857c2a72643 |
| docs/r1/proposals/C1_CHAIN_REBIND_DRAFT_20261213.md | f46b74f12ceac0cd90f57b4e7d83c0e4ffca1091820b55ce189acd7de08dc668 |
| 执行树 | 63824c96380b4771e7bde3bff45a56aa063539bb |
| harness | a3fedbbd44309b3fdf99d853ad841b9ec2c299e2 |
| compute-20261213-07-c1-chain-check | c980cde0656e9fe099ec0542c5c07ab314167a4a |
| chain_check.json | 0915d3867a663251e4425a56719f228465707b3ba76f876085a8e8b3bed7aa5e |
| run_record.json | df607e01db6ea6aaacf489af0db1701ed703c482ed31edb634d991d919a03120 |
| SHA256SUMS | 38d08f6ab055656a8d024b56e67ba80e691f15999c522e43df7f491daae6ac23 |
| binding-r9.json | d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f |

收据目录为 `docs/r1/reports/c1_chain_rebind_20261213/attempt-02/`。文档差异检查、收据全量等值比较、代码哈希和 PLAN 消费行检查通过。仅改文档，无代码套件要求。
自主决定保留原始执行树，单独记录合并点 6334eca4。此草案取代 -11 的占位行，保留原始签署前检查的地位，明确替代检查发生在发布之后。正式读取仍需签署、门禁及发布权限、另行派发。

## Tier E 修订与补充核验

取代 d9a53c8be 的原行，唯一差异是采用 20694d3ebf400391fd8446154c697b97bc684d2d §6。UTF-8 行文不含末尾换行，SHA-256 为 `820cf9fda7b347e88ca3b1f55aa3481ac96bd6001798bc181402fe55cb91e79e`，与 AUTHOR 第 8 项一致。

原流程未在替代链检查前记录 §4.3 的预演。本轮在替代检查之后用干净检出 63824c963、origin/main 99abe5f2c、origin/c1-chain-checkout-20261210 3c5d35977、harnessa3 核验仓库中已提交的 sweep1 和 sweep2 测试收据副本（5cdc1989、ac08fce0）。禁止 open_partition 和 builder_source，分别检查收据哈希、读取模式 release_row 全字段等值、check_prerequisite_proof，均 PASS。仅为本地元数据验证。派发前仍须按签署条款核验现场收据，确认已发布签署行并使用 attempt-02 绑定，不能沿用旧计划 §4.1 的 attempt-06。
