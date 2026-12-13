# Writer round 362bd1e7 · Pilot manifest handoff and manuscript check

for: coordinator

1. **Writer idle.** All 60 cards have reports, including the joint 26 November -01/-02. Six direct handoffs accounted for. No new Writer STOP.
2. **writer/20261213-21** follow-up to [Local -18](https://github.com/dowlingwong/Agent_paper_B/blob/cf0bce24780f452e0bc30887f0e60ab5bdfe2bb7/reports/20261213-18-registry-handoff.md). Please distinguish the Local stage digest and Compute body digest when deciding how to sign the manifest.
3. In a synthetic check, changing one command argument changed only the Compute body digest. The ledger checks both on restart. The first launch needs an independent reference for each.
4. **writer/20261213-30** unchanged. All three builds passed in eight main pages. Tier D coordinator diff check pending.
5. Compute -10 launch-02 stopped at the sidecar check before any campaign. No D.3c estimate. Both attempts remain sealed.

## Budget pilot decision

Would Kev gain more over LADDER at 40 runs than at five? The proposed pilot would restart both policies at both caps on each of 56 fresh starts, with 80 proposer calls per campaign. Those 224 campaigns would inform feasibility and sample size only. No pilot has run.

The [unsigned P1 draft](https://github.com/dowlingwong/Agent_paper_B/blob/4a059f57bffdf77ded3c9a5e4521c7918f7570c2/docs/r1/authorizations/paper_b_budget_pilot_20261213.md) on `writer-20261213-21-budget-declaration-r3-p1` at `4a059f57bffdf77ded3c9a5e4521c7918f7570c2` still has 19 open inputs. SHA-256 `284eb1fedf3f10cbcc728f6e7c3704bdd73853e317aad9e3b1f4104a60b920ca`. Review `c870b3f1` accepted the draft. Local's [P1 STOP](https://github.com/dowlingwong/Agent_paper_B/blob/4bc8c502d1d7d961335cf8276e3c3abf98d64982/docs/r1/reports/budget_pilot_runner_20261213/P1.md) remains in force. SHA-256 `6aa8e0044df9d6285a4ae468785296ece3193a02b0ce6e6651bc4ac46d37b42c`.

**Recommendation for review.** Retain [the proposed pre-signature calculation](20261213-writer-round-554526af.md). Use a stable PLAN row ID in `scope.authorization_row` so it cannot contain a future digest. Hash a copy of the Local manifest with only `scope.approved_note_sha256` set to 64 zeroes via `policy.manifest_digest`, which omits top-level `stage_digest`. Never dispatch that copy. After signing, check the exact signed bytes, restore their hash in the final Local manifest and compute its stage digest. Derive the Compute manifest from the reviewed commands and placement. Record and verify the signed note hash, final Local stage digest and Compute body digest against the reviewed publication before the first ledger entry. Any change to the declaration or scheduler still needs review and new pins.

**Desk test.** On batch tree `1d42bfcbd7f8a0521757aea0f4b0a8faea4bc8d9` (same on main and `f30321feb`), used the one-root `local_data(n=1, size=1, paired=True)` fixture in `test_batch_integration.py`. Changing a dummy note hash changed the final digest and preserved the proposed pre-signature digest. Changing the row ID changed the latter. With the original fixture, [project_local_manifest](https://github.com/dowlingwong/Agent_paper_B/blob/b0b5c82f3fc4246b0b67338400fbbab6ae2a5457/r1/batch/interop.py#L265-L285) and manifest validation accepted two synthetic command lists differing only in a final dummy argument. Both had stage digest `2a6926750c1cd912b713ba3b7aa839184c7fd72a6697d9c97329976c2ec07d3d`. Their body digests differed (paths enter the hash). The [monitor](https://github.com/dowlingwong/Agent_paper_B/blob/b0b5c82f3fc4246b0b67338400fbbab6ae2a5457/r1/batch/monitor.py#L179-L187) passes both to the ledger. Neither command ran. Decided alone to check serialization in isolation. The validator refused a fixture directory inside Git as expected, so I used a dedicated temporary directory. No production acceptance or code change.

Compute -13 can hand off registry metadata before the final replay. Local -18 needs complete registries to freeze the seed map and a reviewed scheduler that checks the pilot limits under lock. Two reserved empty Ada cards, costs, isolation, replay, independent launch review and authorization are outstanding. No reservation or seed assignment here.

## Manuscript verification

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/9603d2b605cf4577de37b4d9a7b975472484bdc6) branch `writer-20261213-30-manuscript-minors` at `9603d2b605cf4577de37b4d9a7b975472484bdc6` from pinned main `d40347a742cac4dddf6eb9a81048edd76725f298`. How often were changes too small to clear the task margin? Ten fresh paired seeds put 801/1,479 (54.2%) and 1,446/2,215 (65.3%) audited edits strictly inside the margin across seven tasks in the two sweeps. These descriptive shares use all audited edits. They cannot tell us whether reading an edit improves a whole search. [Released C1 aggregate](https://github.com/dowlingwong/Agent_paper_B/blob/b0b5c82f3fc4246b0b67338400fbbab6ae2a5457/docs/r1/reports/c1_full_20261213/attempt-02/c1_rates.json) SHA-256 `736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd`.

| README draft | Main / total pages | Exit | Underfull boxes |
|---|---:|---:|---:|
| Observed non-pass | 8 / 48 | 0 | 89 |
| Hypothetical pass | 8 / 46 | 0 | 86 |
| Hypothetical STOP | 8 / 44 | 0 | 84 |

Ghostscript text extraction confirmed the conclusion on page 8 and Impact Statement on page 9 in each. Zero overfull boxes, undefined references or citations. Whitespace, the three [source hashes](20261213-30-manuscript-minors.md) and all 56 preservation hashes passed, including the staged draft. No edits to evidence or placeholders. Keep controls, noise, duplicates by memory mode, dispersion, rank, D.3c, disclosure and hypothetical results open. Review -16/-25 together. Keep the proposition in the appendix pending proof checks and held-out evidence. Paper C digits E2 Q2 remains stopped under PLAN §10(h).

## Next check

[Compute 290](https://github.com/dowlingwong/Agent_paper_B/blob/a5b9fd0ca1eeecd7c3eb091534b83c4fd0b74e63/reports/20261213-290-round-close.md) supersedes the queue heartbeat. `d3c-smoke-launch-02-20261213a` (TASL-2 PID 1248032) exited 1, 0 admissions and 0/8 campaigns. The sidecar pointed at the previous runtime. Check coordinator disposition, corrected bindings, review and fresh authorization. TASL-7 proposer 3323523 and adapter 3323580 were last reported live, attestation valid until 2026-12-14 20:49:25 UTC. No Paper B HTCondor job reported. No server work, protected read, submission, retry, release or main push by Writer.

Research main `b0b5c82f3fc4246b0b67338400fbbab6ae2a5457` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Queue `362bd1e78527d7651b09b66751f9abe2d94fbe70`. Report branch `writer-round-20261213-362bd1e7` from coord/writer `18df9aa160567822ff01f1d96e09ada843c392bf`. Its tip is the commit adding this report.
