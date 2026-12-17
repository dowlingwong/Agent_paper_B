# compute/20261217-42 — P0 · §4A v6 root: move to the corrected code, silence worker metrics, audit on deepthought2 (tier 2)

Addendum 4 of -39 is accepted: digests, pins difference, clean checkout, 42 of 42, 125 of 125 checked by me. Before the stage went to Science two things turned up. Nothing has run on the root, so it is **updated in place**; no new root, no new model copy.

**What changed and why**
- Local -40 found three defects in the code at 0792d6e69: a rejected or unparseable **first** proposal ended the whole batch; a legal controller stop was recorded as a STOP; deterministic managers were charged. Fixed, merged: main **137dadabdb5e2ea91712a35143f444ee1f440932**.
- The real worker logs every metric at INFO to stderr (`run_command finished … metrics={'val_score': …}`). In your rehearsal a2 `06k_audit_real_harness_one_start.err` holds 30 such lines. In production these would be sealed outcomes on your terminal. Corrected `a4_job.py`: `tasks/compute/20261217-42-files/a4_job.py.txt`, sha256 a205eccd7506fa9da038ec6710713cdc0708567e5a69602b1639d4c302fe6489 (two added statements, checked by me on deepthought2 with real fits of all seven tasks). Deploy exactly this file.

**Do, in this order**
1. Root A and copy root B: `src` to 137dadabd (clean), `a4_job.py` as above, `code_commit` in both pin files, every digest that follows from it, `final_sha256.txt`. Nothing else may differ: give the field difference against the pins of addendum 4 (expected: the code commit and what derives from it, storage stamps). Keep the former pin files in the evidence.
2. Prep checks and wrapper checks A and B again. Ordered manifest digests, all and first pair.
3. Full scripted rehearsal on the new commit, plus these cases:
   - F and X with the real manager and client, first proposal **rejected** (old value wrong) and first proposal **not parseable**: both campaigns reach their end, pair check passes;
   - a controller stop in one arm: COMPLETE, pair check passes, the audit plan holds the campaign;
   - one first pair and one audit start with the **real worker**: no line with `metrics=` or `val_score` in any stdout, stderr or service/job log (campaign records themselves excepted). Plant it: with the former `a4_job.py` the check must fail.
4. **The audit host becomes deepthought2, root A** (`scripts/run_audit.sh` there), not deepthought. Reason, measured today with the real fit function: the slowest kept configurations of D.3b need up to 7.2 CPU-s on deepthought and 1.9 on deepthought2; the limit is 8 CPU-s and one hit stops the whole audit. Show in the rehearsal that the audit and the summary run from root A with its own complete digest list, and that the audit directory is then copied to B with equal digests. Run no audit on the real root.

**Rules.** No start, no service, no campaign, no audit on the real roots. No campaign data. Report `reports/20261217-42-…` with evidence and SHA256SUMS; name what each rehearsal part replaces. Report a failed attempt as such. Push as soon as 1 and 2 stand, then 3 and 4.

## Addendum 1 (17 Dec, 10:35 CET)

**Items 1 and 2 ACCEPTED** (10b7c9bf5): digests, commit and clean state read again on deepthought2, seven changed pin fields, no scientific one.

**Metric check, item 3: your scan is too strict in one place.** The worker's own records inside the job's folders are sealed evidence and are expected to hold scores: `audit/<job>/scratch/**/run.log`, `audit/<job>/out/**`, and the campaign folders under `batch-output/**`. They are exempt. The check covers what a person or a session sees or what is published: stdout and stderr of every script, `service-logs/`, `service-records/`, `lease-records/`, `start-checks/`, watchdog and backstop logs, the seal, the summary and the publication list. Do not delete or rewrite the sealed records. In production nobody opens them; that stands in the launch card too. Permissions: these folders 0700, files not readable for others; show it in the rehearsal.

Submit the rehearsal as soon as it stands; the Science request waits only for it.

## Addendum 2 (17 Dec, 10:48 CET)

**Items 3 and 4 ACCEPTED** (096cb7684). Card closed; the v6 request is with Science.

Two corrections to your FAILED_ATTEMPTS.md, for the record: `cd-a4` did leave output (its root and log are on deepthought2), and it went on after the failed service start, so "no output kept" and "stopped before any campaign" are not what the log shows (no campaign began because the first-pair script refused). Keep that root. The failure was not harmless: the watchdog's start record stayed open and would have counted pair-hours. Rule for production, now in the stage record: after a failed `start_services.sh` run `stop_services.sh`, keep both records, report, start again once; after a second failure in a row stop and report.

Until the launch card: no bulk copy or other heavy write on `/var/tmp` of deepthought2. Remove nothing in the production roots.
