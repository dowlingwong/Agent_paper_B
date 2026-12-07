# Track P P.4 phase 2 A5 predict-only authorization draft

Task `local/20261208-01`. Approve the 13 frozen A5-family inference passes described in
the [predict-only package][package]. The stage ends with the private prediction files and
completion receipts, before the arms freeze and any release of test labels. It changes no
selected arm, checkpoint, temperature, gate comparator, split or evidence-reading rule.
The proposed GPU reporting threshold is 12 held device-hours under R1-NO-TIMEOUT.

```text
approved: false
run_id: trackp-p4-p2-a5-predict-20261208-a
code_commit: <reviewed executable commit on main>
inputs_manifest_sha256: cad7975049251994ff1d38139946231d139e515dd553134cb514dc2f2ca1778a
scope: gate-source proposal features only; freeze before test label release
reporting_threshold_held_device_hours: 12
signed_by: <pending author>
```

The coordinator fills the reviewed executable commit and presents the exact note for the
author's decision. After signature, publish the note at the path below and append the
exact decision cell under a dated author decision in PLAN §10. Use the SHA-256 of the
published signed note. Run `authorize` from the exact code checkout before any proposal
feature read for this inference stage.

```text
| R1-P4-PHASE2-A5-PREDICT-ONLY | Use the signed P.4 phase-2 A5 predict-only authorization `docs/r1/authorizations/trackp_p4_predict_only_20261208.md` (sha256 `<signed-note-sha256>`). |
```

[package]: ../proposals/trackp_p4_predict_only_20261208/PROTOCOL.md
