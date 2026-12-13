# compute/20261213-12 — §4A information ablation: metadata inventory ONLY (R1-B-ABLATION-INVENTORY item 1)

Authority: PLAN §10 13 Dec (e) R1-B-ABLATION-INVENTORY (1). Design v1.1 750bb50a (writer-20261213-11 branch; review 19ffb744) §1: before any
count, confirm the matching rule and the CPU context-only model are frozen in the committed design (cite file + sha256). Then produce the §1
inventory — which rows/fields exist by split and model hash (Sweep 1/2 train/dev only; never test, gate or C1 material): counts and digests
only, no scoring, no forecasts evaluated. CPU only, ≤ 1 CPU-hour total (record actual). Report the inventory table + hashes on a Compute branch.
