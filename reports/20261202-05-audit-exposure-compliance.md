# compute/20261202-04 — premature G.5 audit-value exposure: redaction and read account

**Result: redacted and reported; no other G.5 audit value found in the pushed Compute reports.** The one
`outcome.value` printed in `reports/20261202-04-round.md` is now `<redacted>`; the commit history keeps the
original bytes as the record, and no force push was used. Node 8's running audit was not touched.

**Task.** `compute/20261202-04` (URGENT, Local STOP `coord/local` `8fa23446`; coordinator verified the exposure
without re-printing the value). **Base.** `origin/coord/compute` `f9f5acfbe` at round 20261202-04.
**Deliverable.** `coord/compute` `325607d14e8092c4e42f826bc722c33ad6c48868` (one-file correction commit).
**Hosts / jobs.** TASL-2 `g5-node8-ar-a1-20261202` (node 8 `audits-wave1` chunk 0) and TASL-7
`g5-main-server2-20261202` were read-only inspected; no submission and no output change.

## 1. What was exposed and what changed

`reports/20261202-04-round.md` line 30 printed the first `autoresearch_fixedtokens` `audits-wave1` row as
`outcome.kind = ok` plus that row's numeric `outcome.value`. The `audits-wave1` rows are held-out audit labels
until the signed T1 release, so the numeric value must not appear in a report.

Commit `325607d14`:

- replaces that one value with `<redacted>` (no other value in the file was touched);
- corrects the report sentence that had called the audit row "label-free output" — it is a held-out audit row;
- leaves the historical commit `f9f5acfb` in place, so the repository history still contains the original
  bytes. No force push, no rebase, no report deleted.

The report's other figures (GPU-seconds, diagnostics counts, PIDs, hashes) are seal/launch metadata and stay.

## 2. Who/what read the row, and the command

The round-20261202-04 Compute session (`session-96dc8d60-45a4-4996-af84-ae18303e89a4`) ran, from the Mac at
about 02:33–02:35Z, this read on TASL-2:

```
ssh tasl2 'N=.../autoresearch_fixedtokens/audits-wave1/chunk-0/attempt-1; \
  wc -l $N/out/audit/rows.jsonl; \
  head -1 $N/out/audit/rows.jsonl | python3 -c \
  "import sys,json;r=json.loads(sys.stdin.read());print({k:r.get(k) for k in (\"unit\",\"seed\",\"arm\",\"outcome\")})"'
```

The command was intended to verify that the audit engine had started (row count and `outcome.kind`). The
comprehension printed the whole `outcome` object, so the numeric `outcome.value` was printed with it. The
mistake is the shape of the query, not the audit job: the next checks use counts, `outcome.kind` tallies,
states, PIDs, hashes and timestamps only, and never print a row object.

## 3. Scan for other G.5 audit values

Scans were run over the pushed Compute reports and the recent Compute task branches. They print file names and
counts only; no value was copied into this report.

| Scan | Scope | Result |
|---|---|---|
| Exact exposed value | tip of `coord/compute` (`reports/`, `docs/`) | **0 occurrences** after `325607d14`; the only pre-redaction occurrence is the same report in older report-snapshot branches and in commit `f9f5acfb`, which the card keeps as history |
| `outcome` + `value` on one line | every file under `reports/` | 6 files; 4 are explicit negative statements ("no label or outcome value was read") in rounds 20261130-10/-24/-08 and the D.3 launcher design; the fifth is the corrected round-20261202-04 line; the sixth is this compliance report, which names the field but carries no value |
| JSON `"value": <5+ decimal>` | `reports/` | 0 files |
| `record_sha256` + `outcome` (full G.5 audit-row shape) | `reports/`, `docs/` | only the inherited G.5 authorization/design drafts and engineering smoke captures, which carry schema examples and engineering values, not a G.5 `audits-wave*` row |
| Recent Compute task branches carrying new captures (30 Nov–2 Dec; the six `compute-2026120*` branches sampled) | `reports/`, `docs/` | no new G.5 audit value; the audit-JSON-shaped hits are inherited TASL-2 CPU / expansion-kit engineering smokes on the base tree, not G.5 label rows |

No other report, log or capture pushed by this worker contains a G.5 `audits-wave*` numeric value. The
coordinator's independent scan of the 30 Nov–2 Dec reports agrees.

## 4. Standing reporting rule

From this report on, Compute reports contain only: row counts, `outcome.kind` tallies, run/attempt states,
PIDs, hashes, timestamps, GPU-second totals and sealed-metadata figures. No audit `value`, no score derived
from audit rows, and no per-row outcome detail of a label or evaluation seed will be printed. Campaign-side
status may give counts and states.

## 5. Node 8 state (read-only, metadata only)

At `03:12Z` the node 8 `audits-wave1` chunk 0 attempt `/…/audits-wave1/chunk-0/attempt-1` was still running:
**11 rows, all `outcome.kind = ok`**, no `STOP.json`, no `job_record.json`/wave-checks yet; runner `591573`
and audit engine `591939` alive. `gpu0` and the operator S13 CPU holder remain held. No job, output or seal
was modified by this task.

## 6. Tests and review

- No repository code, spec, note, evidence file or seal changed; `r1/tests` does not apply. The only change is
  the report correction commit.
- This is a corrective report, not a code unit; no independent review is required by the card. The
  coordinator is asked to verify the redaction diff and the count-only scan.
- `decided alone`: corrected the one exposed value and the false "label-free" sentence, kept the historical
  commit (no force push), used only metadata queries afterwards, and did not touch the running audit.

## 7. What happens next

The G.5 switch order of `compute/20261202-01` continues: let node 8 `audits-wave1` chunk 0 finish, then
`campaigns-wave2`, `audits-wave2`, wave checks and `seal-node`; after node 8 seals, Titanic `audits-wave1`
chunk 1, then addenda 2–4. Independent work while the audit runs: `compute/20261202-02` (Paper C E2 Mac
supervisor and deepthought2 watcher, then the label-free failure-injection preflight) — Paper B first, no
pilot job.
