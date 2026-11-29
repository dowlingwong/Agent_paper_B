# Re-check — D.3a Ada P7 revised record (b47c84fe)

**Verdict: NOT ACCEPTED.**

**Reviewed tip:** `b47c84fe` on `origin/compute-d3a-ada-20261129` (parent `ef1e9881`, the tip
reviewed in `D3A_ADA_P7_REVIEW_20261129.md`). The commit is docs/captures only; the original P7
result files and the four branch assets are unchanged, and three new result captures are added.

**Previous review:** `D3A_ADA_P7_REVIEW_20261129.md` at `c40fad6a` (verdict ACCEPTED WITH MINORS).
This re-check supersedes that verdict for `b47c84fe`.

**Scope:** re-check of the material minors from the first review (MINOR-1, 2, 3, 5, 11), a check
that no new claim is unsupported, and a recomputation of the hashes of the new files. The P7 gate,
per-arm table, peak and span are re-checked only to confirm the revision did not disturb them.

## The P7 result itself still checks out

Nothing in the P7 result changed. The 13 hashes in §6 (the original ten plus the three new result
files) all match the committed bytes; the gate is still 46/276 = 16.6667 % ≤ 0.1853 PASS; the
harness-only sensitivity is still 46/200 = 23.00 %; the peak is still 21,697 MiB used / 26,735 MiB
free from attempt 2; the attempt-2 server span is still 02:08:41Z–02:40:54Z = 32 min 13 s. The
per-arm table is unchanged and still matches `worker_gate.json`. The 14-campaign, 276-trial,
230-success, 46-failure, 15-skip, 0-runtime-error totals still match. The new result-file hashes
also match their §6 entries:

- `cache_prompt.txt` `096cf9d57c67a89126d82f94b2279f53266576dcda83400a8cc6d1972d0d7774`
- `attempt-1-env-failure.log` `09472fa8f86e81f688d6feb2b12e535fe897e97aadfbda2101536bc867e9f922`
- `run_copy_hashes.txt` `5fef70e98b1e06731be741787b77190f9c1a91d8f2feb7c5d13c03e1412b103e`

`run_copy_hashes.txt` also records the four script hashes and the generated `manifest.json` /
`observed.json`; the four script hashes are identical to the branch assets
(`8d3343af…`, `a154c774…`, `695bf3a3…`, `ffdc616a…`). MINOR-13 is resolved.

## Material defects that remain (new in b47c84fe)

### BLOCKING-1 — `captures/packages.txt` is now a failed import, but §2 still says PASS

At `ef1e9881`, `captures/packages.txt` was the passing capture:

```
{"numpy": "2.4.4", "pandas": "3.0.3", "scikit-learn": "1.8.0", "scipy": "1.17.1"}
```

At `b47c84fe` the same path now contains:

```
python=/data1/zli538/paperb_d3a_20261129/venv/bin/python
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ModuleNotFoundError: No module named 'numpy'
```

`ENVIRONMENT.md` §2 still says "Shim tree and four package versions | PASS (`packages.txt`,
`pins.txt`)", and §1 still lists numpy 2.4.4, pandas 3.0.3, scikit-learn 1.8.0 and SciPy 1.17.1 as
pinned and "imported through the shim". The committed capture cannot support that PASS; it shows
the venv failing to import numpy. The old passing capture has been overwritten, so the four
versions are no longer evidenced by any `captures/packages.txt` (the `pins.txt` shim hash is not a
version capture). This is a material setup-record regression, not a P7-gate regression: the run
logs show the smoke trained and produced `val_auc`/`val_acc`, but the setup check itself is now a
failure.

**Exact fix:** re-run the version query with the audit shim on the path
(`PYTHONPATH=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada`) and commit the passing output
showing all four audited versions (and `langchain-openai` 1.7.3, which §1 also claims). If the
current traceback is a deliberate negative control (venv without the shim), move it to a distinct
file such as `captures/packages_no_shim.txt`, state that explicitly, and add the passing capture as
`captures/packages.txt`; then update §2's citation.

### BLOCKING-2 — `captures/sparse_checkout.txt` is not the P7 paper checkout and contradicts §1

`ENVIRONMENT.md` §1 says:

> Paper checkout | `137105071d8c8419cdd03f9ed78406a838d7ac8f`, sparse checkout of `r1`, `sweep2`,
> `results/r1/noise` and the five pinned docs (`captures/sparse_checkout.txt`)

The committed `captures/sparse_checkout.txt` says:

```
repo=/data1/zli538/paperb_d3a_20261129/work/d3a_prod_ada_20261129/repo
3eae683e8f27132ad965dc2c21ef04dd729a4392
docs/r1
r1
results/r1/noise
```

This is a different repository path (`work/d3a_prod_ada_20261129/repo`, the production-route
checkout, not the P7 paper checkout), a different commit (`3eae683e`, the main merge, not
`13710507`), and it omits `sweep2`. The capture therefore does not support the §1 claim and
directly contradicts the record's commit. `pins.txt` still says `paper_commit 13710507…`, so the
record is internally split: the pin file names `13710507`, the new checkout capture names
`3eae683e` at a different path.

**Exact fix:** capture the actual P7 paper checkout — `/data1/zli538/paperb_d3a_20261129/repo/paper`
at `137105071d8c8419cdd03f9ed78406a838d7ac8f`, showing the sparse paths `r1`, `sweep2`,
`results/r1/noise` and the five pinned docs — and replace `captures/sparse_checkout.txt` with it.
Alternatively, correct §1 to the repository and commit the current capture actually names and
explain why the P7 run's manifest was pinned against a different checkout; do not cite a
production-route checkout as the P7 paper checkout.

## Resolved material minors

- **MINOR-1 resolved.** §5 now distinguishes attempt 1 (seed 6301, `rc=1`, env failure) from
  attempt 2 (seed 6301 `rc=0`, seed 6302 `rc=0`), states the three `run.status` lines, and names
  both per-seed run IDs. §6 names both IDs, the attempt-1 21,509 MiB peak and the mixed
  `gpu_samples.csv` span with the 68 s gap. The run-identity contradiction is fixed.
- **MINOR-2 resolved for the record's purpose.** §6 now says `cache_prompt false` is the harness
  default and cites `result/cache_prompt.txt`, which reproduces the pinned harness's
  `R1-CACHEPROMPT-FALSE` block and records `llamacpp_cache_prompt() = False`. The false citation to
  `server_argv.txt` is gone. Residual: the file is a code/default capture, not a per-request wire
  capture; a request/`llm_call` event showing false on every call would be stronger, but the
  stated claim (harness default) is now supported.
- **MINOR-3 resolved.** §6's Exit row now cites `result/run.status` (`ec6c912b…`) for the three
  `seed ... rc ...` lines and `result/run-b.log` (`b5ab55b9…`) for `worker_gate_rc=0` / `done`.
- **MINOR-11 resolved.** §6 now states that the embedded `task` is `compute/20261127-27` and the
  `design_note` mentions a G6 audit, that the current card does not ask for one, and that no audit
  output exists. The stale fields are disclosed rather than silently contradicting the card.

## Remaining minors

- **MINOR-5 not resolved.** The commit is docs-only, so the two stale asset texts remain:
  `run_p7_ada.sh` line 4 says "One RTX 6000 Ada card (card 2)" while the script uses card 7, and
  `worker_gate.py` line 10 says "the D.3 pre-declaration §10 limit of 12.99 %" while
  `FAILURE_RATE_LIMIT = 0.1853`. The record now states the correct card and limit, but the assets
  still contradict it. Comment-only; fix the two texts.
- **MINOR-9 not resolved.** §1 now says "with only the binary and model paths moved", but the argv
  also adds `--host 127.0.0.1 --port 8095 --no-webui`; the prior production-route record calls
  `--no-webui` the accepted P7 exact-runtime addition. State the operational additions explicitly.
- **MINOR-6 partially resolved.** `host_facts.txt` supports uid 1008 and the host facts;
  `server_runtime.txt` supports the `ldd`/`$ORIGIN`/`patchelf 0.14.3` claims; the P7 `gpu7.lock` is
  captured by `run-b.log`. Still unsupported or uncaptured: the setup `gpu2.lock`; the P.4
  "held card 2" statement; the `uv pip install --target` build; the staging speed narrative; the
  GGUF source revision and the "sha256 in `captures/pins.txt`" pointer (pins.txt still has no GGUF
  line; the manifest's `model_sha256 = 2959c1b0…` is the only hash); and `langchain-openai` 1.7.3
  (the new `packages.txt` neither lists it nor imports numpy successfully).
- **MINOR-14 remains.** `manifest.json` still has no seed field; the seeds are captured in
  `run-b.log` and the run records only. Traceability only.
- **NEW-3 — dangling citations.** §1 cites `captures/scope_affinity_check.txt` and
  `captures/active_jobs.txt`; neither file exists in `docs/r1/reports/d3a_ada_20261129/captures/`.
  The similarly named files under `docs/r1/reports/d3a_production_rev6_20261129/captures/` are for
  a different host/CPU set (`parent_cpus=16-31`, `child_cpus=16-31`, a TASL-2 G5 job), not Ada
  `64-79` or the Ada data cache. Add Ada-specific `scope_affinity_check.txt` (showing
  `taskset -c 64-79` and the 20 GiB scope) and `active_jobs.txt`, or remove the citations; do not
  point at the TASL-2 production files.
- **NEW-4 — the attempt-1 log does not contain the claimed `ImportError`.** The new
  `attempt-1-env-failure.log` shows the timeline, `server_ready=1`, `smoke_end seed=6301 rc=1` and
  `STOP smoke seed=6301 rc=1`, but no `ImportError: langchain-openai is required…` text or
  traceback. §5 still states that exception and cites the log. The failure is corroborated; the
  claimed cause is not. Add the attempt-1 stderr/traceback or soften the claim to "failed at the
  first proposer call, rc=1".
- **Observation — `host_facts.txt` is post-run.** The capture is timestamped
  `2026-11-29T03:17:29Z` (after the 02:40Z run) and shows `/data1` 1.8T available, while §1 says
  1.9 TB free (the earlier `host.txt` shows 1.9T). Time-dependent, not a contradiction, but the
  capture is not a setup-time snapshot.

## What must change before this can be accepted

1. Fix BLOCKING-1: restore a passing `captures/packages.txt` (with the shim on `PYTHONPATH`) that
   shows numpy 2.4.4, pandas 3.0.3, scikit-learn 1.8.0, SciPy 1.17.1 and `langchain-openai` 1.7.3;
   keep the current traceback only as a clearly labelled negative control, or remove it, and update
   §2.
2. Fix BLOCKING-2: replace `captures/sparse_checkout.txt` with the actual P7 paper checkout at
   `137105071d8c8419cdd03f9ed78406a838d7ac8f` showing `r1`, `sweep2`, `results/r1/noise` and the
   five docs, or correct §1 to the checkout the capture actually names and explain the difference.
3. Add Ada-specific `scope_affinity_check.txt` and `active_jobs.txt` (or remove the citations).
4. Add the attempt-1 stderr/`ImportError` text or soften §5's claimed exception.
5. Fix the remaining MINOR-5 comments, MINOR-9 wording, the remaining MINOR-6 claims and MINOR-14.

No rerun is required for the P7 gate, peak, span, per-arm table or the 13 result hashes: those
remain correct. The rejection is for the revised setup record's new contradictions, not for the P7
result.

## Checks run

```
git fetch origin --prune
git log --oneline -2 origin/compute-d3a-ada-20261129
# -> b47c84fe D.3a Ada P7: fix run identity, cache_prompt evidence and setup captures
#    ef1e9881 D.3a Ada P7 result: worker gate PASS ...

git diff --stat ef1e9881 b47c84fe
# -> ENVIRONMENT.md + 7 captures, 121 insertions, 33 deletions (docs-only)

# all 13 section-6 result hashes at b47c84fe
for f in $(git ls-tree -r --name-only b47c84fe -- docs/r1/reports/d3a_ada_20261129/p7/result); do
  printf '%s  ' "$(git cat-file blob b47c84fe:$f | shasum -a 256 | cut -d' ' -f1)"; echo "$f"
done
# -> all 13 match §6, including cache_prompt.txt 096cf9d5…,
#    attempt-1-env-failure.log 09472fa8…, run_copy_hashes.txt 5fef70e9…

# new setup captures
git cat-file blob b47c84fe:docs/r1/reports/d3a_ada_20261129/captures/packages.txt
# -> ModuleNotFoundError: No module named 'numpy'
git cat-file blob b47c84fe:docs/r1/reports/d3a_ada_20261129/captures/sparse_checkout.txt
# -> repo=.../work/d3a_prod_ada_20261129/repo; 3eae683e...; docs/r1; r1; results/r1/noise

# dangling citations
git ls-tree -r --name-only b47c84fe -- docs/r1/reports/d3a_ada_20261129/captures
# -> no scope_affinity_check.txt, no active_jobs.txt
git show b47c84fe:docs/r1/reports/d3a_production_rev6_20261129/captures/scope_affinity_check.txt
# -> parent_cpus=16-31, child_cpus=16-31 (TASL-2, not Ada 64-79)

# attempt-1 log
git show b47c84fe:docs/r1/reports/d3a_ada_20261129/p7/result/attempt-1-env-failure.log
# -> lease/ready/rc=1 lines only; no ImportError or traceback

# run-copy hashes
git cat-file blob b47c84fe:docs/r1/reports/d3a_ada_20261129/p7/result/run_copy_hashes.txt
# -> four script hashes match the branch assets; manifest/observed match §6
```
