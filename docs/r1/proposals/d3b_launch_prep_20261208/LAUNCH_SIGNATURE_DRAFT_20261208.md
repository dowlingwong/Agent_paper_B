# D.3b signature package (draft)

Task `local/20261208-06`. Draft base
`dd1f1fe00f7abc1aa66fc5204d75bc8137864c35`. The independent launch-commit
review accepts exact launch commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`.
The same-job smoke receipt and capacity measurements are pending.

1. Take the proposed ID and the 14-row [production roster draft][roster],
   SHA-256 `a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6`.
   Confirm the ID is unused. It remains unreserved until stage approval.
   Use [the smoke's campaign manifest][manifest] byte-for-byte, SHA-256
   `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f`.
2. Take [the production deployment draft][deployment], SHA-256
   `0e25e6c952f53b3e78f2f923d7bb65f8c3a041d74b07ed855473733cc116c2d4`.
   Under `held_fields.same_job_smoke_sha256`, replace `null` with
   the digest of the published, accepted smoke receipt. Keep the
   original smoke deployment at `deployment.draft.json` pinned by the
   engineering receipt. Stage the resulting production deployment as
   a separate file and put its exact SHA-256 in the launch note. Keep
   the roster SHA-256 in the deployment and the original campaign
   manifest hash in both the deployment and launch payload.
3. Fill the unsigned [canonical note][note] with the accepted receipt
   path and hash, the measured capacity and the resulting deployment
   digest. Recheck the published [launch-commit review][review], SHA-256
   `8a3420335697a8dba4927cb75f014317805765641296bf744b7852195131cd05`.
   It records `Code-Commit: ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`
   and `Verdict: ACCEPTED`. Route the filled note for independent
   acceptance before the author's decision.
4. After the author's signature, the coordinator sets only `approved`
   and `signed_by` in the reviewed note's single text key block to
   `true` and `author`. Hash the resulting canonical file and use that
   hash in the PLAN cell below. Publish the exact accepted review and
   smoke receipt, the author's decision and signed note, and the
   reviewed production deployment. Compute checks the live reservation
   and runs the reviewed entry at the pinned detached checkout.

## Proposed PLAN §10 publication text

Use the actual signature date and section suffix. Replace the angle-bracket
fields with the recorded reply and exact reviewed or published values before
committing the signed row.

```markdown
### 8 December 2026 (<next suffix>) — D.3b closed-loop launch (author)

The author signs the reviewed D.3b closed-loop launch package (8 Dec 2026, in the coordinator session: "<author's exact reply>"). Run d3b-prod-20261208-a on the rev 7 Ada direct route with the signed D.3b environment. Run A3 and A5 on the same 126 instances as D.3a, 252 campaigns in 14 chunks, W = 20 and at most 80 LLM calls per campaign. A6 is excluded. Use the frozen A3/A5 record under R1-ARMS-FROZEN-CONFIRM, the official same-job smoke <engineering job ID and receipt SHA-256>, and the exact launch-commit review <review SHA-256>. Audit on deepthought and run the frozen paired analysis once. R1-D3B-UNCONDITIONAL applies.

| ID | Decision |
|---|---|
| R1-D3B-LAUNCH | Use the signed D.3b closed-loop authorization `docs/r1/authorizations/d3b_20261208.md` (sha256 `<signed-note-sha256>`) with paper commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. |
```

[note]: ../../authorizations/d3b_20261208.md
[deployment]: deployment.20261208.draft.json
[roster]: chunk_roster.20261208.json
[manifest]: campaign_manifest.draft.json
[review]: ../../reviews/D3B_LAUNCH_COMMIT_REVIEW_2_20261208.md
