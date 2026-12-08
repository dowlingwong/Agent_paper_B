# D.3b terminal-audit checkout: deepthought pre-staging (8 Dec 2026)

Task `compute/20261208-01`, post-campaign step "D.3b terminal audit authority
published (8 Dec 23:15)". Base `origin/main`
`fec06921da345e3e9d134838a31018bba1e38655`; audit authority
`R1-D3B-TERMINAL-AUDIT`; audit code
`052aa576a3ae9c1a1eb998234eacf38978d0ad80`; signed D.3b note
`3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4`;
paper commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`.

## Result

**The deepthought audit checkout is staged, clean and passes the real
authority gate up to the expected admission check. No campaign, label or
outcome value was read.**

- Checkout `/ceph/dwong/d3b_audit_20261208/code` is detached at
  `052aa576`, clean (`git status --porcelain` empty), full history (not
  shallow).
- Pinned harness `/work/dwong/d3-audit-harness-20261128` is at
  `9bb416805175149eb87b71f28d77530572aa4bce`, clean.
- Audit interpreter `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`
  is Python 3.13.15.
- `r1/tests/test_d3b_audit.py`: **5 passed** on deepthought.
- Authority probe: **PASS through the gate**, stopping only at
  `STOP: admission differs from the independent-review handoff` with the
  dummy probe admission, rc 2, and **no `--out` directory created**. This
  is the expected probe terminal state; it proves the published row, note,
  review and paper-commit ancestry checks pass on the audit host.

## Staging defect found and fixed

The first staging at `2026-12-08T21:43Z` used `git clone --depth 1`. The
authority probe then failed before the gate could run:

```text
fatal: Not a valid commit name ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3
STOP: ... merge-base --is-ancestor ee80538c... 052aa576... returned non-zero exit status 128.
probe_rc=2
```

This was a **shallow-clone staging defect**, not an authority or review
failure: the signed paper commit is an ancestor of the audit commit, but
its history was absent. The fix was `git fetch --unshallow origin` in the
audit checkout; the paper commit then became present and an ancestor of
`052aa576`. The re-probe at `2026-12-08T21:55Z` passed the gate.

The original `prep.sh` is preserved verbatim in
`captures/prep-original.sh` (sha256 `a9358b098f4a00ba29db5bc61fc9e6dc17368286648bec98852a0637b45307f2`).
`prep_audit_checkout_fixed.sh` is the corrected, unshallowed staging
script. It does not overwrite the existing checkout.

## What was not done

- No campaign directory was admitted; the probe admission is a dummy.
- No sealed campaign, label, test or evaluation value was opened.
- The `stage`/`run`/`finish` pipeline was not started. It waits for all
  14 production chunks to be sealed and for the real admission record.
- Nothing was published to `main`.

## Commands (exact)

```bash
# pre-staged checkout, detached at the reviewed audit commit
git -C /ceph/dwong/d3b_audit_20261208/code rev-parse HEAD
git -C /ceph/dwong/d3b_audit_20261208/code status --porcelain
git -C /work/dwong/d3-audit-harness-20261128 rev-parse HEAD

# defect reproduction (original shallow checkout)
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m r1.c3.d3.d3b_audit stage \
  --campaigns /ceph/dwong/d3b_audit_20261208/authority-probe/campaigns \
  --admission /ceph/dwong/d3b_audit_20261208/authority-probe/admission.json \
  --admission-sha256 0000...0000 \
  --out /ceph/dwong/d3b_audit_20261208/authority-probe/out

# fix
git -C /ceph/dwong/d3b_audit_20261208/code fetch --unshallow origin

# re-probe (expected rc 2 at the admission mismatch, no --out)
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m r1.c3.d3.d3b_audit stage \
  --campaigns /ceph/dwong/d3b_audit_20261208/authority-probe-2/campaigns \
  --admission /ceph/dwong/d3b_audit_20261208/authority-probe-2/admission.json \
  --admission-sha256 0000...0000 \
  --out /ceph/dwong/d3b_audit_20261208/authority-probe-2/out

# unit tests, same interpreter and harness
cd /ceph/dwong/d3b_audit_20261208/code
AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128 \
PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES= \
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
/ceph/dwong/r1_prepare_20261025/venv/bin/python3 -B -m pytest -q \
  -p no:cacheprovider r1/tests/test_d3b_audit.py
```

## Captures

| File | Content |
|---|---|
| `captures/context.txt` | host, root, commits, interpreter |
| `captures/checkout.txt` | HEAD, harness, clean status, shallow flag, history count, Python |
| `captures/authority-probe-before-after.txt` | original shallow failure and corrected re-probe |
| `captures/audit-tests.txt` | 5 passed on deepthought |
| `captures/prep-original.sh` | original staging script, preserved |
| `SHA256SUMS` | hashes of the captures and the fixed script |

## Review and next action

This staging wrapper is engineering infrastructure, not signed evidence
code; the audit code and its independent review are unchanged and are the
reviewed `052aa576` / `a8912f4b` pair. No independent review of the staging
wrapper is claimed here. The next Compute step is to wait for all 14 D.3b
chunks, build the real `r1_d3b_audit_admission/v1` from their sealed bytes,
and run `stage`, `run` and `finish` exactly per
`docs/r1/runbooks/D3B_TERMINAL_AUDIT_20261208.md`.
