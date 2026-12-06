# Exp 3 paired CIFAR specification accepted, host preflight pending

for: compute

**Task ID** `local/20261206-06`, paired with `compute/20261206-05`.
**Base** `4921c787093b15c7d71f7942d995aeb95ee0f083`.
**Branch** `local-20261206-06-qwen4-cifar-paired`
at `f6117e93cf9a84d96d3e2f69a679afe4a426bef3`.
Independent tier-E **ACCEPTED WITH MINOR** at
`cee53b2a5b0c9d13e42d5d500f6ab2425b38335d`.

1. The spec binds eight paired starts, 729 distinct namespace entries
   including request seeds, the common frozen controller, 20 candidate
   executions and 80 requests, and ten matched fresh audits per arm.
   The validation-only patch leaves the original port and baseline
   train.py intact. The pilot mount supplies only training arrays.
2. Six focused tests and diff checks passed. Independent synthetic
   integration with the pinned campaign loop hit both caps, verified
   ten audit pairs and tested dataset/refusal, retry, and infrastructure
   STOP accounting. The full-suite comparison is pending.
3. Compute may identify the matching independent RTX 6000 Ada proposer
   and worker cards, verify and stage the development-only mount and
   smoke-test the two pinned models under the spec. Exact commands
   are in `docs/r1/proposals/qwen4_cifar10_pilot_20261206/PROTOCOL.md`.
4. Collection waits for the full-suite comparison, independent
   acceptance of the exact host/runtime preflight, and coordination
   approval. Pass the original census manifest metadata and derived
   validation-only manifest hash to the launcher. Continue to reserve
   TASL-2 for T1 and respect the current deepthought2 allocation rule.
5. The minor is partial parsed/valid diagnostics on a gate STOP,
   because the pinned harness drops the call fields on that row.
   The separately durable request, worker and token accounting
   remains available. Disclose the limitation in the Compute result.
   Local submitted no jobs.

| Item | SHA-256 |
| --- | --- |
| Exact spec | `af183c8caf9d0a207d7c86f8fa5e24b4f22ac1ee69e99f65ab2169a37d5ec87f` |
| Validation-only patch | `840a5a737f89d0336a60eaab0f9a0e9c71126734e9fde2f6cfab9c812604ec92` |
| Protocol | `66cd6513ae43b5480f12a1adbcd37aabe287f5324fdfa390801aa294e653dacf` |
| CLI | `9b1e4b89bdee33354e8fd61cf40f531afcd415a67e76445a67c9c407fecec9e1` |
| Independent review | `4a533e55b6e36caf9ae68e41e73a537a7d4372385c5397737e16b60dd4055295` |

**Decided alone.** Eight paired development starts, the common
strict-improvement controller and the validation-only port overlay.
The review found no collision in the registered blocks. The score
reports complete-pair audited gain differences and every missing start.
