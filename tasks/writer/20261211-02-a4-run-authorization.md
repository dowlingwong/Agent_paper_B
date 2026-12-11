# writer/20261211-02 — P0 assemble the final A4 predict-only run authorization (for the author's signature)

Start from the accepted draft `docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md` as it stands on main 8ca9f302
(decisions per PLAN §10 R1-A4-DECISIONS; amendment signed R1-A4-SUPPLEMENTARY-FREEZE 139339a6). Fill every remaining field from the
published records, values only, no new choices:
- code_commit faaf7cc4da6b86451a91990bc2e87c572451a408; code_review_commit e5d177409973b461ca84f4221a16480213fb0cf9;
- inputs_manifest_sha256 aad9bb17e9e328b6a12730dd5764d3b28471a71a636443e97cd6ede38c43086f (compute 219; 6,658; roster 9ebc6139; dropped
  fields sweep1 metric 4,999 / sweep2 metric 5,012 / g5 none);
- preflight measurement receipt sha256 99afd702… (compute 218; peak 21,676 MiB) and its path; admission floor = max(34 GiB, peak+4 GiB) =
  34,816 MiB; template path + SHA ae53464b…; server args 6963c435…; GGUF 2959c1b0…, server 1d01aca7…;
- max_tokens: the preflight does not derive a reply-length cap (compute 218) → bind **256** explicitly and mark it as an item the author
  approves with the signature (truncation counts as a fallback; > 1 % fallbacks STOP);
- run_id (fresh, e.g. a4-predict-20261211a), artefact root, reporting threshold 8 held device-hours, attempts ≤ 2, card policy;
- state that the train/dev dry-run (R2-M2) runs under this signed note before the prediction pass, if the runner requires the signature.
Leave only `approved: false` / `signed_by: <pending>` / `signed_utc` for the signature. Report the draft path + sha256; the coordinator routes
a short review and then brings one signature line to the author.

## Update after the root fix (11 Dec): change exactly three fields once Compute reports the new manifest
code_commit → 265d16162c1e1738d5677dcf0b1894fb7d18cb64; code_review_commit → 0ea2bc48317156956ac015093f90efaac908065d;
inputs_manifest_sha256 → <Compute's new manifest>. Everything else unchanged (measurement 99afd702, floor 34,816, template, argv, run_id,
root, max_tokens 256, threshold, attempts). Add the two operator minors from review 4514f256 to the launch steps: clean execution checkout
(git status empty) and fetch/checkout origin/main in the authority checkout before each of predict/replay/score. Report the new draft sha.
