# compute/20261217-57 — P0 · §4A confirmation: pin builder, and can a second card pair help (tier 2, no launch)

for: compute · written 20:03 CET · runs beside -45, **which goes first in everything**: the wake of the batch, the report at 28 pairs or 01:00, the end of the batch.

Local -56 walked the whole confirmation path (`reports/20261217-56-a4-confirmation-readiness.md` on `coord/local`, branch 256ee5e95, suite running). Two gaps are yours.

**A. Pin builder.** The pilot pins came from scripts of yours that are in no repository. Put one program on a remote task branch (no local branch): inputs roster, environment record, limits, roots; output `pins-full.json` and the pins of the first start, for any N and the arms of the roster (F, X, L). `seed_registry` = the roster; fields for the durable roots as `launch_wrapper.py` of Local's patch reads them; digests of the deployed files computed, not typed. Proof: with the pilot's inputs it gives the two pilot pin files of amendment 1 byte for byte (5d05bd17…, ef7447f4…), or a list of each differing field with the reason; with the test roster and three arms it gives pins that `validate_pins` accepts.

**B. Second card pair, from records and read-only queries only.** The author asks to use good cards first. The pilot runs on 2 × L40S. Candidates: the RTX 6000 Ada cards of `ada_server` (eight, 28 to 37 GB free this afternoon). The design wants the same GPU model for all arms of a start; different starts may use different pairs if the stage says so. Table, one line per item: GPU memory against our 23.6 and 11.4 GB; driver and llama-server build; whether `/ceph` inputs, worker and controller environments exist there; free disk; systemd version and `RuntimeMaxSec` for user scopes; whose jobs use the cards and how steadily; what is known of token rate there; what would have to be copied, in GB. Result: ready, ready after named steps, or no. **Start no model, reserve nothing, copy nothing.** One connection, few queries.

Nothing on the pilot root, no load on deepthought2 (CPUs 80-87 and both cards stay free of it). One report.

## Addendum 1 · 20:17 CET · report 6e22bd9a0 accepted, one change to the builder

Both pilot pin files byte for byte: accepted. B accepted as "no": the confirmation stays on the two L40S of deepthought2. No Ada work follows.

**Change:** the builder accepts only 20 fits per campaign. One audit per root needs 10 × (starts + campaigns): 1,680 in the pilot, 4,480 at N = 112 with three arms. Science noted that the pilot's 2,240 gives no allowance. Let `limits.audit_fits` be either the ceiling (so that the pilot files stay byte-identical) or exactly this planned number, and the first-start limit by the same rule; refuse everything else. The confirmation will use the planned number. Check that `validate_pins` and the admission of the batch accept it with three arms, retry of one campaign included. Own tests and `test_a4_pilot_batch.py`, no full suite. Then push the branch; I merge. -45 still goes first.
