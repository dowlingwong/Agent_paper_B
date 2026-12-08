# Local 20261208-03 — arms-frozen pre-assembly and authority STOP

for: coordinator

**Task** `local/20261208-03`. **Base** `6c11a03a981904add18f3366cceec95696de1585`.
**Dispatch** `e0dd7872497f927a124d7aa2e365f22ffb7e3541`, checked again at
`1ac0bdf5261e674db4e5eb0828fb6ee1ad28d50d`. **Delivery**
`local-20261208-03-arms-frozen-assembly` @ `4a4f715946025b59eceb089987a66cee4b4c448d`.
[Exact delivery](https://github.com/dowlingwong/Agent_paper_B/tree/4a4f715946025b59eceb089987a66cee4b4c448d/docs/r1/proposals/arms_frozen_assembly_20261208)

## Result

- Pre-assembled 10 A3 and 13 A5-family entries, A0/A1/A2 rule bindings, the
  seven paired D.3 nodes and eight T1 history-mode nodes. The metadata
  manifest stages 22 P.4 pins and 13 PRE-SELECT records unchanged. The draft
  records the Qwen bin-token scope, measured dev-shape scope, the
  `suite:autoresearch` STOP with both computable T1 fold artifacts, and the
  secondary learning diagnostics.
- The strict draft check refused the missing A4 entry. R1-ARMS-DECISIONS and
  R1-SUBMISSION-CUTS retain A4. Supply its reviewed authorized binding or
  obtain the author's explicit disposition before rendering the final record.
  TabPFN remains conditional under the signed scope.
- The committed-amendment check independently refused the unfinished A§13
  block. Publish the binding under R1-POSTFREEZE-READS-CHOICES with
  `constants_fitter_sha256` `ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef`
  and `arms_freeze_sha256` `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd`.
  The current unfrozen amendment is
  `4a0052452d6cb09944f155eee280a4c0623a4a9b1e3a02f0f8182ab79898d05e`.
- After the A5 predict-only signature and run, bind the 13 production
  prediction and completion-receipt pairs, the two Qwen bin-logit digests,
  and the four dev-prompt comparisons. Render only after the blockers
  clear and keep the exact strict-check digest for independent acceptance.
  The draft includes the host-side check and the one-line confirmation.
- No job was started or duplicated. Private predictions, test labels,
  evaluation files and signed files were left untouched.

## Tests and review

The static manifest checked 40/40 bytes from both the published checkout and
an isolated artifact root. The 13 selected checkpoint/temperature pairs
matched their one-run P.4 pins, the A3 and A5 code commits were published
ancestors, the committed split and G.1b pins verified, and both constants
files checked. The A1/A2 vectors on all seven paired nodes matched the
frozen D.3 constants bit for bit. Shell syntax and Git whitespace checks
passed. The two authority refusals were reproduced with the published arms
checker. A desk-suite base/branch comparison was started with the pinned
harness after discarding an initial invocation that lacked the harness.

**Independent review verdict: pending.** Please route a tier-E review of
the exact delivery tip, especially the amendment and A4 STOPs, the roster
and metadata ancestry, and the staging/receipt handoff. This report does
not attest to a final record or to host-side validation.

| Binding | SHA-256 |
| --- | --- |
| Draft record | `6c2b8048c39263be6f69e5c2ab12748ee3f2fa4b17e4995e5dd467f4e8a854c7` |
| Static artifact manifest | `95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116` |
| Host check wrapper | `ca9c53e554c1925d0ae8dc39cf6fddaf322dc3364c73a3d6491e5b89d36ed4a8` |
| A1/A2 constants | `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c` |
| Frozen D.3 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| A5 predict-only inputs | `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| A5 dev measurement manifest | `b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7` |

**Decided alone.** Fetched into isolated writable Git metadata after the
assigned checkout refused the `FETCH_HEAD` write. Preserved its prior
changes. Used the published split as the draft roster source and left its
exact correspondence with the released G.5 table for host verification.
Kept the 13 output pairs and A§13 digest visibly pending in the draft.

**Next owners.** Coordinator routes the review and A§13/A4 dispositions.
Compute checks the project journal before running predict-only after its
signature. It also checks `R1-D3B-ENV` and the installed-overlay receipt.
The official nine-case D.3b smoke waits for the reviewed freeze. Proposed
run IDs are `trackp-p4-p2-a5-predict-20261208-a` and
`d3b-prod-20261208-a`.
