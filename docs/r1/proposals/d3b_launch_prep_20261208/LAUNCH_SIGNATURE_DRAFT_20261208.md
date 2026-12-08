# D.3b signature package (draft)

Task `local/20261208-06`. Draft base
`36a0f22d9a47f0f84bd707288dd1b41ca124aaec`. The independent launch-commit
review accepts exact launch commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`.
The nine-case same-job smoke `d3b-smoke-eng-20261208c` passed. This draft binds the
Compute receipt, measured smoke timings and the reviewed D.3a-based
capacity estimate. The proposed reporting threshold is 45 held
device-hours and requires the author's confirmation with the launch decision.

1. Take the proposed ID and the 14-row [production roster draft][roster],
   SHA-256 `a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6`.
   Confirm the ID is unused. It remains unreserved until stage approval.
   Use [the smoke's campaign manifest][manifest] byte-for-byte, SHA-256
   `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f`.
2. Take [the production deployment draft][deployment], SHA-256
   `22e20cc9a646648827da65a1a9728c3709cee3dc6da4bfc89c538333d0c6bc10`.
   It binds [the Compute receipt][smoke], SHA-256
   `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac`,
   at delivery commit `85be524fd09927acb9356e1caa9182fb87b2b474`.
   The engineering deployment at `deployment.draft.json` retains
   the bytes pinned by the smoke. Use the production roster and
   the original campaign manifest hashes in the launch payload.
3. Check `SHA256SUMS.launch-note` and verify that the published [smoke
   and capacity review][capacity-review], SHA-256
   `1f8d02e4a40784796b2d1a5b2e6757af1981dcdf0938a5c28d6193e6b068e92c`,
   identifies the exact receipt and supports the estimate in the unsigned
   [canonical note][note]. Recheck the published [launch-commit
   review][review], SHA-256
   `8a3420335697a8dba4927cb75f014317805765641296bf744b7852195131cd05`.
   It records `Code-Commit: ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`
   and `Verdict: ACCEPTED`. Route the filled note for independent
   acceptance before the author's decision.
4. After the author's signature, the coordinator sets only `approved`
   and `signed_by` in the reviewed note's single text key block to
   `true` and `author`. Hash the resulting canonical file and use that
   hash in the PLAN cell below. Publish the exact accepted review and
   smoke receipt, the author's decision and signed note, and the
   reviewed production deployment. The roster and deployment retain
   `"approved": false` in their reviewed, hash-bound bytes. Keep the unsigned package manifest as
   the review record and record the signed note digest at publication.
   Compute checks the live reservation and runs the reviewed entry at
   the pinned detached checkout.

## Proposed PLAN §10 publication text

Use the actual signature date and section suffix. Replace the angle-bracket
fields with the recorded reply and exact reviewed or published values before
committing the signed row.

```markdown
### 8 December 2026 (<next suffix>) — D.3b closed-loop launch (author)

The author signs the reviewed D.3b closed-loop launch package (8 Dec 2026, in the coordinator session: "<author's exact reply>"). Run d3b-prod-20261208-a on the rev 7 Ada direct route with the signed D.3b environment. Run A3 and A5 on the same 126 instances as D.3a, 252 campaigns in 14 sequential chunks, one card at a time, on any RTX 6000 Ada that is empty at that chunk's admission, W = 20 and at most 80 LLM calls per campaign. A6 is excluded. Use the frozen A3/A5 record under R1-ARMS-FROZEN-CONFIRM, the official same-job smoke `d3b-smoke-eng-20261208c` (receipt SHA-256 `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac`), and the exact launch-commit review SHA-256 `8a3420335697a8dba4927cb75f014317805765641296bf744b7852195131cd05`. The author confirms the 45 held device-hour reporting threshold under R1-NO-TIMEOUT (3), covering all held leases for this run, including per-chunk startup, infrastructure-loss attempts and retries. Report immediately to the author when the threshold is reached. Report measured Kev sidecar GPU time separately from service elapsed seconds. The signature also authorizes the deepthought terminal audit, G7 assembly and one frozen paired analysis run. After independent tier-E acceptance, the coordinator publishes R1-D3B-TERMINAL-AUDIT with the audit commit and review digest under this signature. Any design change returns to the author. R1-D3B-UNCONDITIONAL applies.

| ID | Decision |
|---|---|
| R1-D3B-LAUNCH | Use the signed D.3b closed-loop authorization `docs/r1/authorizations/d3b_20261208.md` (sha256 `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`) with paper commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. |
```

[note]: ../../authorizations/d3b_20261208.md
[deployment]: deployment.20261208.draft.json
[roster]: chunk_roster.20261208.json
[manifest]: campaign_manifest.draft.json
[review]: ../../reviews/D3B_LAUNCH_COMMIT_REVIEW_2_20261208.md
[capacity-review]: ../../reviews/D3B_SMOKE_PASS_AND_CAPACITY_CLAUDE_REVIEW_20261208.md
[smoke]: ../../reports/d3b_smoke_20261208/captures/d3b-smoke-eng-20261208c/receipt.json
