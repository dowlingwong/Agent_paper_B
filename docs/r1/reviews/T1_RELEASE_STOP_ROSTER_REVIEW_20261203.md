# Tier-E review of the T1 release preparation after the MetaMaze and ETTh1 STOPs

**Verdict: ACCEPTED at `0aff4eae65f5d10b712dd6b866c97eee17b53afc` for unsigned desk preparation.**
I reviewed `local/20261203-02` against published base
`e62be027a32dc8a831db056be54c2dfec6821793` and the task card at coordinator
`b6f1c38cd8b99a90491a1f49499390d1f1d25add`, card SHA-256
`25eaa89f2436b56fbcf0a34d3efd8e1726d223094a6bbe96e6e50cf41030fb78`.
The four changed files are proposals. Review used committed sources and synthetic data for
assembly routing. No sealed payload was opened and no evidence job or release was run.

## Dispositions and included nodes

- R1-G5-METAMAZE-EXCLUDED fixes the primary roster at seven sealed main nodes plus Titanic.
  The checklist binds Titanic's published node receipt and seven attempts. The optional
  Forest Cover sibling requires a verified clean node seal. Its running attempt in the
  cited Compute report is a pending record. Both outcomes keep the same eight primary
  nodes under S9. [PLAN §10](../PLAN.md#10-open-decisions),
  [Titanic ledger](../reports/g5_t1_release_inputs_addendum_1_20261203/RECORD.md),
  [Forest Cover status][forest-status]
- The candidate records node 8's STOP 3 and STOP 9, the prior exposure and redaction, and
  the S13 admission disclosure. MetaMaze's one attempt ended in the signed timing STOP
  before audits. Its attempt and node receipt hashes match the reviewed Compute report.
  ETTh1's wave-2 check and node receipt hashes match the published ledger. The signed
  G5-DIV A threshold decides ETTh1's STOP despite the helper status `wave 2 checked`.
  All three nodes contribute zero label or soft-target rows. [Checklist][checklist],
  [MetaMaze STOP][meta-stop],
  [ETTh1 ledger](../reports/g5_t1_release_inputs_addendum_3_20261203/RECORD.md)
- The unsigned amendment preserves ν = 5 for OGBN Arxiv and Breakout MinAtar and the
  signed standard-deviation-matched Student-t scale. The six other primary nodes and the
  conditional Forest Cover sibling use Gaussian. The excluded expansion nodes' launch
  declarations remain traceable. R1-BX-D8-CONFIRM-V31 still governs partial T1 coverage
  and the leave-one-suite-out STOP for the missing autoresearch suite. [Amendment][tails]

## Bindings and exercised paths

- I independently assembled both candidate summary maps from committed G.1b copies.
  After substituting a synthetic amendment digest, both printed cells exactly match
  `release.row_text("T1", "traindev", ...)` for the nine-binding variant. The eight-binding
  variant also round-trips through the exact train/dev grammar and dated author-table
  parser. Both variants fail the test-release grammar. The summary → assembly → runs
  digest chains and all five published note/spec pairs match committed bytes. The two
  split versions have equal T0 blocks and equal assignments for all eight original T1
  nodes. The primary roster has 32 train, 16 dev and 48 test instance slots.
- With a synthetic derivation and file-access stub, the real G.5 addendum resolver and
  routing code accepted Titanic and optional Forest Cover using their published specs.
  The primary output had precisely the eight admitted nodes. The only possible sibling
  was Forest Cover, and no evaluation block was produced. Adding either the MetaMaze or
  ETTh1 spec to either command variant refused before derivation. Both Bash blocks and
  the embedded Python parsed. The proposed fallback explicitly omits Forest Cover from
  both the preflight set and the assembly arguments and requires a fresh exact tier-E
  review. The post-release receipt instructions make the sibling digests conditional.
  [Procedure][procedure]
- Verified the original preregistration digest and original builder reference, all eight
  amendment code pins at `8af98215ef10558d3aef944ba84ffe71ff260fa3`, published base and
  candidate, the PRE-SPLIT amendment and the D8 guard. The original signed launch
  executable comparison passes with the five separately pinned specs excluded from the
  comparison. The amendment's exact key set matches the resolver. The candidate leaves
  the signature fields pending and the amendment unfrozen. `git diff --check` passed.

## Handoff and review trail

P11 C15 still requires accepted assembly coverage before label assembly and accepted
release coverage before the T1 release row. This review supplies neither of those
host checks. The final roster, seal and run metadata, exact amendment and release
bindings, and independent package review remain publication prerequisites. The author
signs the release cell and the coordinator publishes it. Test and evaluation release
requires its own post-freeze decision.

I reproduced STOP 14 for node 8 using only the main-spec roster. The helper also
refused when supplied out-of-scope addendum names. The readiness entry correctly
calls for the main-spec result and the signed node-8 disposition, plus reconciliation
of the addenda through their receipts and signed rules. [Post-G.5 readiness][readiness]

The follow-up to `a3be8aa11b79e4631be593e3377888f69e2938ee` closes the three
review findings by correcting the publication responsibility, spelling out the
eight-node preflight change, and making sibling receipt digests conditional.

VERDICT: ACCEPTED

[checklist]: ../proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[procedure]: ../proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md
[tails]: ../proposals/G5_TAILS_PREREG_AMENDMENT_DRAFT_20261130.md
[readiness]: ../proposals/POST_G5_READINESS_20261130.md
[meta-stop]: https://github.com/dowlingwong/Agent_paper_B/blob/25bb569d3146848467de6f59f851700889039199/reports/20261203-06-round.md#finished-deliverable--metamaze-addendum-2-stop-and-node-seal
[forest-status]: https://github.com/dowlingwong/Agent_paper_B/blob/9eb089a1983371c76ffe868d5c8cefbd01434f8a/reports/20261203-17-round.md
