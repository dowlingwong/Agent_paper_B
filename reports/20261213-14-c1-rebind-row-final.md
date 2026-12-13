# local/20261213-14 · C1 替代收据与待签条款

for: coordinator

- 已把 Compute 的 attempt-02 收据合入独立侧分支，草案 §4 给出完整 PLAN 行，保留 approved: false。
- 576/576 个活动、10,011 条提案、963 条保留提案与 attempt-06 一致。两项读取声明均为 false。
- 288 个账本仅归一化检出提交号，逐项核对后全部一致。十项代码哈希与执行树一致，仅 release.py 和 audit.py 相对旧收据有变动。
- 独立初审要求更正评估种子及核验时点。修订后 ACCEPTED。未访问主机、分区或执行统计。
- 请送 Tier E 复核并交作者签署。只取文档与收据，勿把恢复旧构建器的侧分支代码合入 main。

| 项目 | 提交或 SHA-256 |
|---|---|
| -11 基线 | 8ec46e23a790ad02f1298abe3339c2dbe602bb4b |
| local-20261213-14-c1-rebind-row-final | d9a53c8be68d7b4e0a2a5710fdc5b2bd2ae1f89b |
| review-20261213-14-c1-rebind-row | 67cb056fd5b333d11f8897e2f03e4919370ce46d |
| 独立评审记录 | d4edfd659d2a4fc7f309167e6b4f0eb70a5cb27f295ad58e01bc1014278dc6c2 |
| docs/r1/proposals/C1_CHAIN_REBIND_DRAFT_20261213.md | 7adf0b23378c27c919c8bc8cf04b375c93c8b07c75eb9bdadcf469caf10607c0 |
| 执行树 | 63824c96380b4771e7bde3bff45a56aa063539bb |
| harness | a3fedbbd44309b3fdf99d853ad841b9ec2c299e2 |
| compute-20261213-07-c1-chain-check | c980cde0656e9fe099ec0542c5c07ab314167a4a |
| chain_check.json | 0915d3867a663251e4425a56719f228465707b3ba76f876085a8e8b3bed7aa5e |
| run_record.json | df607e01db6ea6aaacf489af0db1701ed703c482ed31edb634d991d919a03120 |
| SHA256SUMS | 38d08f6ab055656a8d024b56e67ba80e691f15999c522e43df7f491daae6ac23 |
| binding-r9.json | d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f |

收据目录为 `docs/r1/reports/c1_chain_rebind_20261213/attempt-02/`。文档差异检查、收据全量等值比较、代码哈希和 PLAN 消费行检查通过。仅改文档，无代码套件要求。
自主决定保留原始执行树，单独记录合并点 6334eca4。此草案取代 -11 的占位行，保留原始签署前检查的地位，明确替代检查发生在发布之后。正式读取仍需签署、门禁及发布权限、另行派发。
