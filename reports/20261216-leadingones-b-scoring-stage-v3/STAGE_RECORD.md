# Stage record · LeadingOnes B · one formal validation scoring (v3, 16 Dec 2026)

Case 20261216-b-leadingones-scoring-v3, Paper B only. Supersedes v2 (request digest 6cfc72bf…, REVISE, manifest 026ef418…, never started). Scorer, forecasts, statistics, criteria and zero retries are unchanged. You settled authority, publication and order of events in the v2 ruling; `PROVENANCE.md` is carried over with the present state of attempts and host. Nothing has been scored.

## 1. Operation

`manifest.json`, SHA-256 `c3d5b7f738d6afb45d6696b7a1aa557a987bbc4aa7877f6754d4e89fcfeeb46d`; its field `operation` is the operation text of this case. The operation ends with the sealed result and a metadata record. Nobody reads the result.

## 2. Your five points

**1. Binding.**
- The decision file holds your card, your verdict and the receipt digest as raw bytes. The operator recomputes the receipt digest from the verdict bytes, and the request digest from the request and its input documents read from git. It requires case, kind, model, effort, sandbox and ACCEPT, and an operation text equal to the manifest's, character by character.
- PLAN: the full text of the cleared row is fixed in the manifest. Owner row and cleared row must be the only rows that name this scoring, at the named commit and at the present tip of main, which is compared with the remote.
- Decision and clearance are read once; exactly those bytes are stored. Manifest and operator are stored too.
- The STOP rules are now in the manifest (`stop_rules`), and the clearance refers to them. The v2 reference was wrong.
- A refused formal start writes one refusal record. Any entry there refuses every later start.

**2. Total limits through final custody.** Three processes, one CPU core for all of them (affinity is inherited, so CPU time cannot outrun wall time).

| Part | CPU | Enforced by |
|---|---:|---|
| Admission, git, development checks, scorer and all its children | 1,500 s | sum read every 0.2 s, session killed; also a kernel limit |
| Sealing process, own work | 180 s | kernel limit, soft then hard |
| Final custody process, own work | 60 s | kernel limit, soft then hard |
| Grace of the three kernel limits | 30 s | |
| **Sum** | **1,770 s of 1,800 s** | checked at admission |

Bytes: five scorer files of at most 180 MiB each and ten side files of at most 8 MiB each, as kernel limits per file; a further scorer file stops the run. Sum 980 MiB of 1,024 MiB, so the total cannot be passed. The final totals, custody included, are in the custody note. Planted overruns in scoring, sealing and custody are all stopped (section 4).

**3. Scorer qualification, `scorer_checks.py.txt`, 14 of 14.** The mask sampler is checked over every draw sequence up to radius 7 at length 8 (40,320 sequences), and by 2,000 seeded draws up to radius 8. Forecast identity: the number that is compared with the price records its own digest at each comparison. For 1,920 refit-cell pairs, all three forecasts, all seven tags, learned and replay part, the digest equals that of the published string (1,115,520 comparisons); tracking changes no metric. In the real run the operator checks that each of the 21,504 learned rows has the actions that the published forecast gives at that row's price, besides equal squared errors.

**4. Terminal record.** The digests of the checked output bytes are compared with the files after these became read-only. The sealing process tells the terminal digest to the custody process before it writes the record. Custody compares the record with that digest and with the expected manifest, case, operator, PLAN commit, request, receipt, decision and clearance, and checks status, exit code, check list, file set, digests and modes. The digest is kept outside the directory and goes into git; `--verify` needs it as an argument. If the attempt process is killed at any moment, the custody process stops the scorer and writes the quarantine. If the custody process itself is killed, no custody note exists: that also counts as consumed and quarantined.

**5. Looking at result values.** The program text names it: one reading of `scoring-result.json` in memory after the scorer has ended. Compared are keys, counts, prices, execute flags against the published forecasts, equality of squared errors between tags, the development flag, and list lengths. No error, payoff, interval or verdict is compared, printed or stored. Messages are fixed texts; of an unexpected exception only the class is kept. `scorer.log` is sealed unread.

## 3. Command

Fresh clone, detached at `910f19f98abf7804943dbc82645086e3f1794ef3`, clean, origin fetched. Manifest, operator, decision and clearance outside the clone. Thread variables 1, `CUDA_VISIBLE_DEVICES` empty, `PYTHONDONTWRITEBYTECODE=1`.

    /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -B <dir>/operator_score.py.txt <dir>/manifest.json c3d5b7f738d6afb45d6696b7a1aa557a987bbc4aa7877f6754d4e89fcfeeb46d <dir>/decision.json <dir>/clearance.json <PLAN commit>

Once with `PAPERB_ADMISSION_ONLY=1` (writes nothing), then the start. Before both, the Coordinator checks owner status, pause, quota and free lane again. No wall-clock limit: the shared file system of the host was slow on 16 Dec, and waiting costs no CPU.

Expected use: 332 CPU seconds and 230 MiB memory at a larger development size on this host; output about 50 MB.

## 4. Operator tests

`operator_test.py.txt` runs the real scorer end to end at lengths 10 and 20 with random forecasts. Receipts: `TEST_RECEIPT.txt` (Mac and deepthought2). Planted cases: 17 refusals, each also for the formal start with its record; terminal-only damage; terminal of another manifest; changed mode or bytes; failed development check; replay mismatch; duplicate key; one changed action at one price; scorer crash; foreign exception with a value in its text; CPU overrun in the scorer, in its children, in sealing and in custody; write overrun in the scorer and in sealing; extra file; unwritable intent; file exchanged before and after sealing; SIGTERM; SIGKILL during scoring and during sealing.

## 5. What is computed (frozen, unchanged)

Primary at the exact mean price on strict straddles, scores equal within a configuration, four configurations equal: context minus informed squared error, and informed minus context net payoff. 32 refit values, 10,000 paired resamples of whole refits, sorted means 250 and 9,750. Lower endpoint above 0: supported. Upper endpoint at or below 0: contradicted. Otherwise inconclusive. The joint claim needs both lower endpoints above 0. Both components are kept separately; an empty configuration makes the test unavailable. The interval measures training variation over 32 refits; joint power is unknown; replay is a path check only.

**Claim limit.** One-step screening in a known kernel at oracle-placed prices. Nothing about terminal gain, transfer, Kev or the gate.
