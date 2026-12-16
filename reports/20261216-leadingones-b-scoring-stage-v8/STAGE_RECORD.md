# Stage record · LeadingOnes B · one formal validation scoring (v8, 16 Dec 2026)

Case 20261216-b-leadingones-scoring-v8, Paper B only. Supersedes v7 (request digest 3e154b6b…, REVISE, manifest bf46001e…, never started). Scorer, forecasts, statistics, criteria and zero retries are unchanged. Nothing has been scored.

## 1. Operation

`manifest.json`, SHA-256 `42db818d866d798205379385f614dcaa39e4cfe0ee71ee0284db1e72cb06eea9`; its field `operation` is the operation text of this case. It now includes the release after the sealed result (section 7), so that one decision covers the stage.

## 2. Your point on v7: the release reading

You found the three v6 points resolved and one gap: nothing durable consumed the separate release reading before exposure. Closed by one program, `release_result.py.txt`, bound by digest in `manifest.release`. Operator, operator tests, scorer and scorer checks are byte-identical to v7.

**Before the read, in this order; any difference refuses and leaves the read unused.**
1. The ledger directory `scoring-release/` exists and is empty.
2. Manifest and release program have the bound digests; there is exactly one attempt directory, of this manifest.
3. main and coord/coordinator are the present tips of the remote. The digests of the terminal record and the custody note equal the ones committed on coord/coordinator.
4. The sealed copy of the operator runs `--verify`, and its answer must be exactly `CUSTODY OK DONE`. That checks the one start, identity, digests, modes, CPU and bytes. A valid FAILED record is refused here.
5. In PLAN on main: exactly the owner row and the filled clearance row for the scoring, and exactly one line with the id of the result row, unchanged. Any later line that names one of these ids refuses.
6. The four prediction files from the prediction commit have their digests.

**The read.** The ledger entry is created exclusively and flushed to disk with its directory. Then the result file is opened, once. Hash, gzip and the written copy come from the same bytes in memory. The table and every later analysis use the released copy, whose content digest is the sealed one. After the ledger entry every interruption leaves the read consumed.

**Test on real synthetic scoring runs** (lengths 10 and 20, random forecasts): 22 of 22 on deepthought (`RELEASE_TEST_RECEIPT.txt`).

| Case | Result |
|---|---|
| DONE | released; copy equals the sealed bytes; no log, no fit file; custody still verifies |
| Second call, same or other output | refused |
| Killed after the ledger entry; killed after the reading; error after the reading | consumed, nothing published, second call refused |
| FAILED record that has a result file | refused before the read |
| Custody digest in git differs; one sealed byte changed; second attempt directory; other program | refused, unused |
| Result row changed or suspended; scoring clearance superseded; main moved | refused, unused |
| Six calls at once | one release, five refusals |

## 3. Resource and custody rules, unchanged since v6

**Writes: bounded by the kernel, no polling.** A rewrite is no longer possible, so bytes ever written equal the length of the files, and the kernel's file size limit bounds both.
- The scorer's four files are opened once, as new files, with `O_APPEND`. On Linux every write to such a file goes to its end, also after a seek and with `pwrite`. The guard supplies this for the scorer's only way of opening a file for writing (`Path.open("xb")`) and its audit hook refuses any other: truncating, changing the flags with `fcntl`, mapping the file, or opening it again by another path. `scorer.log` is append-only too.
- Admission helpers and the scorer's git calls run with a file size limit of 0. They can write no file; their output comes through a pipe, at most 8 MiB.
- The operator writes each of its own files once, at most 8 MiB each.
- Sum: five files of 120 MiB and twelve of 8 MiB, 696 MiB of 1,024 MiB, from the start record through the custody note.
- The custody note also records the kernel's write counter. It must lie between the bytes on disk and those bytes plus 8 MiB of text to pipes.

**Memory dumps.** This host hands the memory of a crashed process to the system's dump service. `RLIMIT_CORE` is 1 for the operator and everything it starts; the kernel documents 1 as the value that also stops a dump into a pipe.

**CPU: nothing is lost when a process dies.**
- The operator and the attempt process are child subreapers. An orphan of any depth comes to them, is killed, reaped and so charged. An ended but unreaped process is counted too.
- After the scorer or a helper has ended, all descendants are reaped first; then the final sum is compared with the limit again. A limit passed after the last reading ends the attempt as FAILED.
- A process that cannot be read although it exists is a STOP. Missing subreaper or counters refuse the start.

| Part | CPU | Enforced by |
|---|---:|---|
| Admission: operator, all helpers and their descendants | 60 s | sum at least every 0.05 s, final sum after reaping |
| Admission + development checks + scorer + descendants | 1,400 s | sum every 0.5 s, final sum after reaping; kernel limit per process |
| Sealing process, own work | 180 s | kernel limit |
| Admission and custody process, own work | 60 s | kernel limit |
| Grace | 30 s | |
| **Sum** | **1,670 s of 1,800 s** | all on one core, so between two readings the sum grows by at most the elapsed time |

**Tests against independent measures.**

| Planted case | Independent measure | Result |
|---|---|---|
| 4,000 MiB rewritten at full speed on one open file, limit set to 32 MiB | file length, sum of bytes on disk | kernel stops at exactly 32 MiB; counter 33,972,987, all files on disk 33,606,949 |
| Scorer aborts | write counter, the host's dump service | FAILED; no memory dump |
| Endless output to the log | file length | stops at its limit |
| Truncate, `ftruncate`, `fcntl`, reopening through /proc | message in the sealed log | refused, FAILED |
| Scorer ends while a child that used 4 s (its own clock) is alive | the child's clock | 4.00 s arrive by reaping |
| Scorer killed, child ended and unreaped after 4 s | the child's clock | 4.00 s arrive by reaping |
| Helper in admission ends before its child that used 4 s | the child's clock | 4.10 s |
| Limit passed between the last reading and the end | children's clocks | FAILED, full amount in the record |
| Counters unreadable at the start, and during the scoring | | refused; FAILED |

**Verification.** One function holds the resource rules; the writer applies it before it writes the note, `--verify` applies it again. The CPU bound must follow from its parts, the retained bytes must equal the directory, the write counter must lie in the range above, the terminal record's bytes must equal its files. The digest of the custody note is now an argument of `--verify`. The operator prints it before the note is complete; the Coordinator commits it to git together with the terminal digest. If that digest is lost, the attempt counts as quarantined. Tested: same-length changes of the counter (your v5 example), both CPU values, the custody CPU and the free space: all refused by the kept digest, and the impossible ones also when the changed note is given its own digest.

**FAILED attempts.** The note now carries the attempt's identity (manifest, case, operator, PLAN commit, request, receipt, decision and clearance digests), so verification needs no side file that an early failure may not have written. If the decision record exists, it must agree. The tests run `--verify` on every FAILED record, the failure before intent creation included; all pass. `clearance.custody` names the two permitted kinds of reading, as `reads` does.

## 4. Command

Fresh clone, detached at `910f19f98abf7804943dbc82645086e3f1794ef3`, clean, both branches fetched. Manifest and operator outside the clone. Thread variables 1, `CUDA_VISIBLE_DEVICES` empty.

    /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -I -S -B <dir>/operator_score.py.txt <dir>/manifest.json 42db818d866d798205379385f614dcaa39e4cfe0ee71ee0284db1e72cb06eea9 <receipt commit> <PLAN commit>

Once with `PAPERB_ADMISSION_ONLY=1` (writes nothing), then the start. Before both, the Coordinator checks owner status, pause, remaining attempt and quota again. No wall-clock limit.

Expected use: 332 CPU seconds and 230 MiB memory at a larger development size on this host; output about 50 MB.

## 5. Operator tests

`operator_test.py.txt` runs the real scorer end to end at lengths 10 and 20 with random forecasts: 247 of 247 on deepthought, a second Linux host that reads the same pinned interpreter from the shared file system (`TEST_RECEIPT.txt`). The operator now needs Linux, so there is no Mac run. The same operator file ran on deepthought2 until the network storage of that host stopped answering at 16:31: 235 passed, 0 failed, the rest not reached. Only the test file changed after that, in two places: how the list of memory dumps is read, and that the test switches dumps on itself, because deepthought starts with dumps off. The formal run stays bound to deepthought2. It starts only when storage and logins there have been normal for 30 minutes and the admission rehearsal passes there. In the tests a local repository stands in for the remote address. In the CPU cases the audit hook is switched off, because it would already refuse the planted processes.

## 6. What is computed (frozen, unchanged)

Primary at the exact mean price on strict straddles, scores equal within a configuration, four configurations equal: context minus informed squared error, and informed minus context net payoff. 32 refit values, 10,000 paired resamples of whole refits, sorted means 250 and 9,750. Lower endpoint above 0: supported. Upper endpoint at or below 0: contradicted. Otherwise inconclusive. The joint claim needs both lower endpoints above 0. Both components are kept separately; an empty configuration makes the test unavailable. The interval measures training variation over 32 refits; joint power is unknown; replay is a path check only.

**Claim limit.** One-step screening in a known kernel at oracle-placed prices. Nothing about terminal gain, transfer, Kev or the gate.

## 7. Release, part of this approval

The author approved on 16 Dec 2026 one reading of the result after scoring, sealing and your acceptance, and its full publication whatever the outcome (PLAN row R1-B-LEADINGONES-RESULT, main 53b62e061). The same day the author set the standing rule R1-BC-STAGE-SCOPE: a stage decision names scoring, reading, analysis and publication once.

- **Order.** DONE; both digests committed on coord/coordinator in `custody-digests.json`; `release_result.py.txt` once (section 2); publication of all files in one commit on main. No step is repeated.
- **Published.** The four scorer files (the result gzip-compressed, digests before and after), `SHA256SUMS`, terminal record, start record, custody note. One table with every frozen quantity: both primary components with intervals and verdicts, each configuration, all seven price tags, the exact rule, the replay check, empty configurations.
- **Not published, not read.** `training.jsonl`, `fits.jsonl`, `scorer.log`.
- **FAILED or quarantine.** No reading. The failure and its metadata are published. No second start.
- **Afterwards.** One Science verdict on the published result, as for every tier 3 stage. No wording about the result enters the paper before it.

**Proportion.** The author's rule asks for checks in proportion to the risk of a synthetic benchmark with computable truth, and that this auxiliary study does not delay the main experiment. The operator gets no further features. If you see a remark that cannot change a result, leak sealed data, exceed the budget or lose evidence, please give it with ACCEPT.
