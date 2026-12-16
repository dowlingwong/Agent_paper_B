# Incident · a closed prediction file was opened during compute/20261216-08 · 16 Dec 2026

**What.** Between 06:04 and 06:10 CET Compute hashed and parsed `/ceph/dwong/paperb_arms_frozen_20261208/artefacts/a5-predict-only/A5/predictions.json` on deepthought2 (SHA-256 662991fa1ee027a20b268f5e0527b510e957417ab22d033645f268caa6bad701; 6,658 forecasts, test proposals included), and listed the keys and part of `complete.json`.
**Shown.** Counts, and the 12-bin forecasts of `digits_mlp__s104` t002 (complete) and t003 (first part). s104 is a development start. No label, outcome, gain, audit or gate value is in that file or was shown. No copy was seen in the transcript.
**Cause.** The Coordinator's card compute/20261216-08 item 1 named the parent tree as a place to look for development vectors. That was an error in the card.
**Effect.** None on any analysis: no forecast was used, joined or compared. The forecasts were frozen on 8 December and the primary gate result was already released. The file stays closed.
**Action.** Card corrected, the running round stopped by the Coordinator, the path named as forbidden, Compute reports its own account. Science sees this note with the next §4A case. Writer adds it to the disclosure of sealed-file searches.

**Closed, 16 Dec 2026, by the author:** contained, not used, disclosed in the paper; no obstacle to §4A (`reports/20261216-author-a5-disposition/AUTHOR_WORDS.md`). The disclosure is in the manuscript, `sections/app_deviations.tex`, main 17f6f11a. The file stays closed.
