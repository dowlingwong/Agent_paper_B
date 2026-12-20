# compute/20261219-75 add. 90: N12, N14 done; C12 waits on Ada access

- Task: `compute/20261219-75` (add. 90)
- Branch: `compute-20261219-75-b4f-launch-binding`, tip **`665487ba740b9b564d037ba18ef43ead9e15b451`** (parent `aa6efee1a5090cf95236e768da6176b2b43a3b1d` = add. 88 containment, tree `01c7458ff6ab3ce193d5892368ed587b57e91b76`). Fast-forward push only.
- Slot: `wt-report-round-close-w-20261215T190424Z` (detached, HEAD unchanged; working files = 665487ba7). The commit was built with a private index. No new local branch. No worktree allocated.

## Done

- **N12:** `--rpc` (and `--rpc=…`) is now in the refused llama-server flag set (`_LLAMA_MODEL_FLAGS`).
- **N14:** a production Python service argv is now exactly `<venv python> -B -m <module>`. The flags between the interpreter and `-m` must equal `["-B"]`. `-I` is refused anywhere, and so is every other interpreter flag: `-E`, `-s`, `-X …`, `-P`, a second `-B`. Local reviews the final argv once.
- **R12 residual (add. 90):** the 19b retry test was re-baselined with slack. That fact goes into the 8h r3 R12 residual for Science.

## Not done: C12 (Ada environment, read-only)

C12 needs two checks on Ada: `ldd` on the pinned llama-server, and a CPU-only `import torch; torch.cuda.is_available()` with no `LD_LIBRARY_PATH`. Both need a fresh health link. The health file is outside this sandbox, and no scoped receipt is published yet (add. 89). C12 runs with the add. 88 Ada containment proofs, at the first Ada contact after the receipt, before any further building on S2c.

## Tests (Tier 2, affected; Mac)

- `r1/tests/test_b4f*.py`: **524 passed**, 0 failed (517 + 2 N12 + 5 N14 cases), on the 9bb4168 harness clone. The clone was clean after the run.

## Changed-file SHA-256 at 665487ba7

```
9ae7b66dba4418d6875c57889b77737bd8760329e7234f8dcf6d46e0c7dc80fd  r1/c3/b4f_lane_services.py
456f38d21b1c6abe75ed6dda0288e2d3290d448396441042e4151c1a935ac813  r1/tests/test_b4f_lane_services.py
```

## Next (add. 88 order)

1. Ada, once the receipt is in: C12, then the containment proofs for each path alone at each priced span. The proof standard for the 30,579 s spans still needs a ruling (see `20261220-75-88-containment`).
2. In-job dead-man wiring on the `ada_lane` run path.
3. The fresh 4 + 40 block, scanned like `scan44`.
4. The paired endpoint fixtures.
5. The consolidation.
6. C4 detached on the final tip.
