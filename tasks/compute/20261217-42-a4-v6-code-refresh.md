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
