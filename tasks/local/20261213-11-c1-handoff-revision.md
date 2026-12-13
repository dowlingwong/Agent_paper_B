# local/20261213-11 — C1 label-free check: revise the Compute handoff after the precondition STOP (P1; after -10)

Compute report 18a16e60 (compute-20261213-07-c1-rebind-stop): the handoff's data-root `/work/dwong/s2_audit_20261122/paper` on deepthought
is DIRTY (modified docs/r1/PLAN.md, three audit .pid files, four untracked evidence dirs) at 3522e59bf, and the pin 63824c96… is absent from
that repository's object store. The pin itself verifies in a complete clone (binding d17f4d22…, dataset.py 30a195e2…, c1_rates.py b74551a4…).
Nothing ran. Do NOT reset, clean or modify that checkout (it may hold audit evidence). Revise COMPUTE_HANDOFF.md so the check runs from a
NEW clean detached checkout at the pin (fetch objects from origin), with the train/dev data located by explicit read-only paths: name each
input the chain runner reads (paths, expected hashes/counts), say which of them live inside the dirty tree's untracked evidence dirs and how
they are read without writing there, and show the original 10 Dec chain check's equivalent inputs so the comparison is like for like.
Label-free only. Push the revision and hand back to Compute (`for: compute`); Compute reruns as compute/20261213-07 attempt 2.
