# Independent Tier E review — Paper C core decision memo

Task `local/20261201-01`. Independent reviewer from a fresh session. The
reviewer did not author the memo or either measurement.

| Binding | Value |
|---|---|
| Published base | `18159038598e63eba4271f7300ca9aee4c78ae61` |
| Review round 1 memo commit | `a928a55d4bfa7ea0340eb1e9741739d7e82abe86` |
| Final reviewed memo commit | `7843aae3c92cabca39c8797fa83fe8f8d5518180` |
| Memo path | `paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md` |
| Final memo SHA-256 | `4a7e9b59e06ef7e7d263e559a6d894a96c4235ee0015400b03741d762c28d440` |

## Independent evidence checks

Read the coordinator card and checked the memo against the signed C(a) retry,
C(b) reissue and PLAN §10. Used pinned Git blobs and a separate standard-library
Python recomputation. Verified 13/13 published C(a) record entries, 12/12 C(b)
execution record entries and 18/18 C(b) transfer entries against their published
manifests. Recomputed the memo's signed-note, spec, C1, summary, coverage and
source-manifest hashes. The accepted Compute reviews provide the evidence for
the source archives and per-seed audits.

**C(a).** The published eight-row summary matches the digest in its successful
506-file seal status. All eight memo rows match the committed summary after
rounding, including 144 terminal comparisons and 452 retained edges. The
published audit review confirms 4,960/4,960 valid seed runs across the 496
configuration audits. Recomputed the C1 medians from the frozen summary and
applied both predicates independently. Both digits modes clear both criteria.
Append-only tabular clears the increment criterion. Tabular without memory and
both modes of both OpenML controls clear neither. The memo correctly uses the
pinned reducer's raw units for the first-keep, terminal and recorded-minus-fresh
medians, and the fresh post-first median divided by `sigma_d` for the
retained-increment stakes reading.

**C(b).** Matched the twelve exact roots to their signed node/seed roster,
ten-seed blocks, C1 basis, paper pin and spec digest. The spec binds the harness
pin. All twelve result digests match the coverage transfer. Each completed
archive's receipt hash matches the 14-entry source manifest. Seed 62000 uses
the completed re-attempt. The failed original and its STOP are preserved outside
the readout. Verified the start and retained configuration union and its ten
covered audit rows per configuration per root. Checked finite ten-seed paired
means and that the sum of retained-edge means equals the terminal mean within
roundoff for each root. Recomputed the following from the source result blobs
and the coverage receipt.

| Node | Trial one kept | Paired terminal median | Retained edges | Retained increment median | Increment / σ_d | C1 regret / σ_d | Valid / expected audits | Stakes floor |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `digits_mlp` | 6/6 | 0.01364890 | 17 | 0.00529230 | 0.80024825 | 0.13720469 | 230/230 | Both |
| `tabular_mlp` | 5/6 | 0.00413750 | 40 | 0.00026125 | 0.07335642 | 0.01747520 | 460/460 | Below both |

No missing or invalid audit rows appear in the reviewed coverage. C(b) takes
all retained edges, including any guarded trial-one keep. Six terminal paired
means contribute per node. The archival and guarded series differ in design.
The memo limits their comparison to descriptive use.

## Decision and scope

The memo's digits-only E2 development recommendation follows the guarded
stakes readout and leaves the confirmatory roster conditional on the
SPT-1 relevance, restore, support, cost and precision checks. It preserves
the separate Q3 go/no-go, E1 eligibility, fresh test split and E-INT
calibration disposition. The raw T0 margin of 0.002 for either node matches
the independently calculated all-edit paired scales. The proposed initial
E2 keep/discard work and subsequent explicit checks for verification,
re-audit and final selection are options for the author under
R1-PAPERC-CORE. The memo authorizes no collection.

## Re-check

Round 1 identified two minor clarifications. The discarded tabular
trial-one root is now correctly named as 62010. The next-stage plan now
specifies that the SPT-1 pick campaigns supply the relevance share and the
C(a)-style fresh-audited increment, with frozen C1 regret supplying the
other criterion. Both changes are present in the exact revised memo. The
re-check found only those two textual edits. The numeric tables and inputs
are byte-identical between revisions.

All linked files resolve at the bound revisions. `git diff --check` passed
against the published base. The unit adds a Markdown memo. No experiment,
raw archive, server or Paper B label, test or evaluation partition was
accessed for this review.

Verdict: ACCEPTED
