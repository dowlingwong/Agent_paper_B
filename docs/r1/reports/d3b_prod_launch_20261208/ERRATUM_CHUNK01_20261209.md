# Erratum — chunk 01 is INVALID, not PASS (9 Dec 2026)

Task `compute/20261208-01`, D.3b HOLD section (9 Dec 00:45; coordinator
review `review-20261208-d3b-attempt03-claude` @ `590fa334`, NOT ACCEPTED).
This erratum withdraws the chunk-01 PASS in report 118, `README.md` and
`CHUNK_LOG.md`. No signed file, chunk byte, seal or campaign output was
changed; this file only corrects their reading.

## Result

**Chunk 01 (`A3`/`digits_mlp`) is not valid campaign evidence.** All 360
charged worker runs failed (`success=False`, empty metrics, 0.1–0.6 s).
The chunk's `rc 0`, 18 campaign summaries and seal
`6d0d6a16…` are real bytes, but they record 360 failed trials, not 18
completed campaigns. The 12 remaining budget items were no-op structured
edits and ran no worker. Record counts: 372 proposals, 360 worker runs,
0 successful worker runs, 12 no-op edits.

The coordinator's D.3b HOLD (STATE.md, 9 Dec 00:45) states this finding;
it is reproduced here from the sealed bytes so the record is internally
consistent.

## Read-only diagnosis (no metric or outcome value read)

Authority to read: the HOLD card item 1, "from one sealed chunk-01
worker's stderr/record report ONLY the exception class and the interpreter
path used". No score, label, metric or evaluation value was opened or
published.

Worker `digits_mlp__s6201` trial 1 (`art/trial-001/run.log`):

- exception class: `ImportError`, direct cause
  `ModuleNotFoundError: No module named 'numpy._core._multiarray_umath'`;
- interpreter path: `Python 3.10 from "/usr/bin/python3"`;
- the failure is the first import of `numpy` in the unmodified
  `train.py`.

Sweep of all 360 worker logs (counts only):

| Item | Count |
|---|---|
| worker `run.log` files | 360 |
| same exception class (`numpy._core._multiarray_umath`) | 360 |
| same interpreter (`Python 3.10`, `/usr/bin/python3`) | 360 |
| worker `success=True` | 0 |

Chunk log evidence: every failed item is `running: python3 train.py` →
`run_command finished in 0.1–0.6 s; success=False metrics={}`.

## Cause — confirmed: the wrapper did not set `PATH`

The inherited tmux global PATH on Ada resolves `python3` to
`/usr/bin/python3` (3.10.12):

```
PATH=/home/zli538/.nvm/...:/usr/local/bin:/usr/bin:/bin:...
```

The campaign interpreter is
`/data1/zli538/paperb_d3a_20261129/venv/bin/python` (3.11.12), and the
`PYTHONPATH` overlay `pydeps_audit_ada` ships cp311 C extensions
(`_multiarray_umath.cpython-311-x86_64-linux-gnu.so`). The 3.10 system
interpreter therefore cannot import the overlay's numpy.

`run_d3b_prod_20261208a.sh` never exports `PATH`. The D.3a runtime driver
did:

```
export PATH="$(dirname "$PYTHON"):$PATH"
```

(`work/d3a_prod_ada_20261129/record/production_driver.sh` line 144). The
D.3b omission is the cause; it is host-side wrapper behaviour, not a
signed-code, model, data or protocol change.

## Consequence

- Attempt 02 is stopped at 2 of 14 chunks; chunk 01 cannot be counted.
  Chunk 02 remains the pre-campaign environment stop already recorded.
- The held total stays 0.616072 h (attempt 01 0.0203 + attempt 02
  0.595772); this erratum adds no device time.
- No attempt 03 was launched. Wrapper fixes W1–W6 are prepared for review
  on branch `compute-20261208-d3b-attempt03-prep`; W2 validates the PATH
  fix with one label-free engineering worker outside the production
  roster.
- Classification of chunk 01 is the coordinator's/author's decision
  (§3.1 host loss re-run from chunk 01 vs rev 7 §10 worker-runtime STOP).
  This record does not choose it.

## Seal manifests added to this record (HOLD item 2)

| File in this record | SHA-256 of the file | Seal it records |
|---|---|---|
| `captures/attempt-02/SHA256SUMS` | `78f79fbeed6387bd9a75fe570a77c381dfd63bd2e66aadbf38d2d2b81de6bc73` | attempt-02 root |
| `captures/attempt-02/chunks/02-A5-digits_mlp-SHA256SUMS` | `60818f549d95d2072d0e1caef5a9f6686008abc2d9c3e68309506d0758704812` | chunk 02 |

Both were copied byte-for-byte from the sealed roots and rehashed on the
Mac; each equals the digest the driver logged at seal time.
