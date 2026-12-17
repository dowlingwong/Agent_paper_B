# Point 1 of the v6 ruling · freshness of the frozen seeds · 17 Dec 2026

Checked by the Coordinator on deepthought2 and deepthought over every folder of 16 and 17 Dec under `/tmp`, `/var/tmp` and `/work/dwong` (82 and 128 folders), by seed number only. No metric, ledger content or outcome was opened or printed.

| Set | Frozen numbers | Uses in any run record |
|---|---|---|
| Starts of the pilot | 11,000,001 to 11,000,056 | 0 |
| Confirmation block | 11,100,001 to 11,100,427 | 0 |
| Audit seeds and reserve | 11,200,001 to 11,204,830 | 0 |

- **Run records** are intents, terminals, campaign ledgers, events, audit plans, audit records and audit caches: 64 folders hold some. Seeds found there: 19,604 entries in the test block of 13 million, 324 small numbers (verification seeds from the released base 20,000, and test values), 3,691 proposer seeds, which are derived by digest and lie outside all frozen blocks.
- **Frozen numbers occur** in rosters, pin files, dry-run manifests, digest lists, prep checks, build and deployment logs and one unit-test file only. None of these is made by a run.
- **The 30 metric lines** of the negative control, the real-worker pair and the audited start belong to the test roster (starts from 13,000,001, audit seeds from 13,200,001).
- **The Coordinator's timing runs** used earlier D.3b configurations and the released start configurations with seeds 901 to 911, fixed in the scripts; their temporary folders are gone. Three of them printed validation scores of hand-typed configurations; nothing was chosen from them except the host of the audit, on seconds.
- The verification seeds (base 20,000, two per trial) are the released constant of all D.3 campaigns and the same for both arms; they were never meant to be fresh.

Limit: folders deleted before this check cannot be searched. The scan covers all rehearsal folders named in the Compute reports -17 to -42 that still exist.

**Runs after this check (17 Dec, 11:50 to 12:45 CET, rehearsals for v7).** Same test block from 13,000,001 (audit 13,200,001); the rehearsal script refuses a roster that holds a frozen number (check `test_roster_no_real_seed`).

**Runs for v8 and v9 (17 Dec, 12:45 to 16:25 CET).** Script `seed_evidence_v9.py` (by Compute; the Coordinator added `cache.jsonl`, which the first pattern missed, and the last runs, and ran it again on both hosts). It reads seed fields only, from intents, terminals, ledgers, events, audit plans, audit records, receipts and caches. All 62 folders of cards -48 and -52 under `/var/tmp`, failed attempts included; 14 hold seeds, 96,345 entries.

| Frozen block | Entries found |
|---|---:|
| 11,000,001 to 11,000,056 | 0 |
| 11,100,001 to 11,100,427 | 0 |
| 11,200,001 to 11,204,830 | 0 |

Starts found: 13,000,001 to 13,000,009; audit seeds 13,200,001 to 13,200,090. `test_roster_no_real_seed` is true in all five scripted rehearsals. The real-worker runs do not write this check; start 13,000,001, audit 13,200,001 to 13,200,010. Per folder: `seed-v9-deepthought2.json`, `seed-v9-deepthought.json`. Four names of started jobs have no folder: one stopped before creating it, one writes under another name that was scanned, two staging steps left only logs.

Outside these folders: the Coordinator's checks of the runner used engineering seeds 901 and 902; unit tests use a fake worker that trains nothing (their fixtures use numbers from 11,200,001 as labels, as before).

**Runs for v10 (17 Dec, 16:33 to 16:50 CET).** The same scan over the ten folders of card -54 on both hosts, failed attempts included: four hold seeds, 1,716 entries, 0 in each of the three frozen blocks. Starts 13,000,001, audit seeds 13,200,001 to 13,200,010. Per folder: `seed-v10-deepthought2.json`, `seed-v10-deepthought.json` (the files for v9 lie in the v9 folder).
