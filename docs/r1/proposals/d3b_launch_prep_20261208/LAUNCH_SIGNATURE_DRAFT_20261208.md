# D.3b signature package (draft)

Task `local/20261208-06`. Draft base
`dd1f1fe00f7abc1aa66fc5204d75bc8137864c35`. The independent launch-commit
review accepts exact launch commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`.
The nine-case same-job smoke `d3b-smoke-eng-20261208c` passed. This draft binds the
Compute receipt and measured smoke timings. The independent smoke review
and production capacity estimate from D.3a actuals are pending.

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
3. Verify that the accepted review identifies the exact smoke receipt.
   Fill the production capacity section in the unsigned [canonical
   note][note] after the estimate is reviewed, then refresh the package
   checksums. Recheck the published [launch-commit review][review], SHA-256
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

The author signs the reviewed D.3b closed-loop launch package (8 Dec 2026, in the coordinator session: "<author's exact reply>"). Run d3b-prod-20261208-a on the rev 7 Ada direct route with the signed D.3b environment. Run A3 and A5 on the same 126 instances as D.3a, 252 campaigns in 14 chunks, W = 20 and at most 80 LLM calls per campaign. A6 is excluded. Use the frozen A3/A5 record under R1-ARMS-FROZEN-CONFIRM, the official same-job smoke `d3b-smoke-eng-20261208c` (receipt SHA-256 `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac`), and the exact launch-commit review SHA-256 `8a3420335697a8dba4927cb75f014317805765641296bf744b7852195131cd05`. Audit on deepthought and run the frozen paired analysis once. R1-D3B-UNCONDITIONAL applies.

| ID | Decision |
|---|---|
| R1-D3B-LAUNCH | Use the signed D.3b closed-loop authorization `docs/r1/authorizations/d3b_20261208.md` (sha256 `<signed-note-sha256>`) with paper commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. |
```

[note]: ../../authorizations/d3b_20261208.md
[deployment]: deployment.20261208.draft.json
[roster]: chunk_roster.20261208.json
[manifest]: campaign_manifest.draft.json
[review]: ../../reviews/D3B_LAUNCH_COMMIT_REVIEW_2_20261208.md
[smoke]: https://github.com/dowlingwong/Agent_paper_B/blob/85be524fd09927acb9356e1caa9182fb87b2b474/docs/r1/reports/d3b_smoke_20261208/captures/d3b-smoke-eng-20261208c/receipt.json
