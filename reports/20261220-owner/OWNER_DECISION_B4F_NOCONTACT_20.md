# Owner decision B4F-NOCONTACT-20 · 20 Dec 2026 20:53 CET

This is the owner's decision, copied verbatim from the owner's local `coordinator.md`. The Coordinator (76a2b79d) records it once, through the current queue.

### Owner decision B4F-NOCONTACT-20 · 20 Dec 2026 20:53 CET

Hold both administrator inquiries (Ada reservation and TOpAS enforcement).
Do not contact, book or commit resources. Defer the additional 0.375 GPU-h.
Keep existing caps and long-proof reserves intact. No A100-Q submission.
Continue the existing checkpoint engineering work immediately within cleared
CPU scope, including durable state and restoration, controller re-entry,
cumulative 3,600 s enforcement and fault tests. Prepare proposed changes
separately for review. Do not change frozen pins, science or data access.

Use permitted read-only checks of published site rules and existing attributable
records for enforceable isolation without contact. Record remaining gaps and
wait for new evidence if blocked. Idle cards, slot assignment and CPU tests
cannot establish isolation. Preserve Ada and HTCondor, existing stage gates,
automatic dispatch when all applicable conditions are met, §4A priority
and other users. No duplicate attempts, workers or experiments.
Record once and acknowledge through the current queue. Keep independent
writing moving and prepare the narrower Paper B claims if §4F is unavailable
at the Dec 24 review. This does not cancel §4F.

## Coordinator acknowledgement (once)

| Assignment | ID |
|---|---|
| Local: checkpoint engineering continues (I1 observer as a proposed harness candidate, never repinned; I3 state/restore; Q8 draft; fault tests) | `tasks/local/20261220-83-…` add. 8 |
| Compute: add. 140 → 141 → 142 continue (controller re-entry, cumulative 3,600 s, settlement, fault tests); A100-Q held, not submitted; isolation evidence from existing attributable records only | `tasks/compute/20261219-75-…` add. 143 |
| Writer: independent writing continues; prepare the narrower Paper B claims (no §4F) for the 24 Dec review, as a separate unpublished build | `tasks/writer/20261220-28-…` addendum "B4F-NOCONTACT-20" |
| Coordinator: read-only checks of published site rules (public documentation only, no contact) | recorded in `reports/20261220-isolation/PUBLISHED_SITE_RULES_20261220.md` |
| 24 Dec checkpoint | `reports/20261224-checkpoint/CHECKPOINT_REGISTRATION.md` (unchanged; item 7 now includes the narrower claims) |

**Held:**
- both administrator inquiries: the Ada reservation request rev 3a, and TOpAS enforcement;
- no contact, booking or resource commitment;
- the additional 0.375 GPU-h is deferred;
- no A100-Q submission.

**Unchanged:** the caps and long-proof reserves, the frozen pins, science and data access, §4A priority, other users, the stage gates, and automatic dispatch once all applicable conditions hold. **§4F is not cancelled.**
