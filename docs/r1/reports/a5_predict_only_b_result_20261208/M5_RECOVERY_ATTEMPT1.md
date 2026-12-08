# M5 — A5 predict-only `-b` recovery attempt-1 artefacts

Closes M5 of the independent review `201d6ab5`
(`docs/r1/reviews/A5B_RESULT_AND_STAGED_FREEZE_DRAFT_CLAUDE_REVIEW_20261208.md`) on the accepted
result record `9a56fd6a9`. The review asked for attempt 1's script bytes and output-manifest hash,
or the diff against `seal_a5_b.py`.

The production run's finalizer hung after all 13 arms sealed. Attempt 1 of the recovery seal wrote a
complete manifest but its own final `rc`-file check accepted only the literal `rc=0`; the driver's
`rc` files contain `0`. Attempt 2 corrected that check and passed. Attempt 1 wrote only inside its own
`a5-predict-b-seal-20261208T1358Z` directory; nothing in the private prediction tree changed.

| Artefact | SHA-256 |
|---|---|
| `captures/a5_predict_b_seal_attempt1.py` (11118 bytes) | `dc31171e5cc539ba3dc099285df4dff50e1f40e8ae7ae335477ebb0874b06282` |
| `captures/a5b-seal-attempt1-run-manifest.json` (34737 bytes) | `13185d16b3b247c0ab2d09ab593b3eda08c1fa0d454d7fd5116ff08844c3d776` |
| `captures/a5_predict_b_seal_attempt2.py` = committed `captures/seal_a5_b.py` | `a8803d3654532fa54aecc667b20f52092530fd23a086e496d9b98f295129c4f4` |
| attempt-2 accepted manifest (`captures/run-manifest.json`) | `01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4` |

Diff attempt 1 → attempt 2 (two lines only):

```diff
-REC = Path("/data1/zli538/paperb_d3b_dev_replay_20261208/a5-predict-b-seal-20261208T1358Z")
+REC = Path("/data1/zli538/paperb_d3b_dev_replay_20261208/a5-predict-b-seal-20261208T1358Z-a2")
-        if not rc.is_file() or rc.read_text().strip() != "rc=0":
+        if not rc.is_file() or rc.read_text().strip() not in ("0", "rc=0"):
```

No prediction vector, test label or evaluation value is in either file; both are sealing/checking
scripts and an aggregate manifest of hashes and counts.
