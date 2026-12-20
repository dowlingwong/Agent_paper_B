# compute/20261219-75 add. 93: C12 RUNPATH, Coordinator choice (a), made mechanical

- Task: `compute/20261219-75` (add. 93 C12 (a); Tier 2, development only)
- Research tip **`7f4ba44c9d31c03df59339b19560b0628d0893d1`** (`compute-20261219-75-b4f-launch-binding`):
  - parent `ede766adf` (F1, F4–F9; `reports/20261220-75-93-containment-f1-f9/`);
  - tree `39d06952504c499f4dc7d12b4a1ef197aac1ae64`;
  - fast-forward push only, private index.
- Slot w: detached, HEAD unchanged (75efeb829). Working files equal 7f4ba44c9. No new local branch; no worktree allocated.
- **No Ada contact, no GPU.**

## Rule (`b4f_lane_services._production_rules`, llama-server branch)

The pinned build's RUNPATH has an empty element, which means the cwd. So a production llama-server spec must:
- set `cwd` to the build's `bin/`, the directory of `argv[0]`. Anything else is refused, `None` included;
- bind **every** shared library in that `bin/` in `files_sha256`. That means every `lib*.so*` / `lib*.dylib`: `libllama*`, `libggml*`, `libggml-base*`, `libggml-cuda*`, `libmtmd*` and any other. The existing start check verifies them. A library added later to `bin/` is refused until it is bound;
- contain `libllama*` and `libggml*` in `bin/`.

Option (c), which changes the pin, is not taken.

## Tests

- `test_b4f_lane_services.py`: the two llama-server fixtures now build a `bin/` with the five libraries and bind them, through a shared `_llama_build` helper.
- New `test_c12_llama_server_cwd_is_bin_and_every_library_is_bound` covers:
  - a wrong or missing cwd;
  - each library unbound in turn;
  - an extra library;
  - no libraries.
- 79 passed.
- **Full b4f suite at 7f4ba44c9: 546 passed, 0 failed** (102 s; harness clone clean).

## Still open in add. 93 (next turns)

1. **F2 + F3:** path 1 as its own process, with its own whole-tree membership (subreaper on Linux), proven against a GIL-bound workload and a double-fork + `setsid` daemon. Then Local's single re-check on the complete fix.
2. **b4f torch runtime.** First name the source record of the torch and dependency versions behind the Kev K/P sidecar timing and calibration evidence. If those versions are not recorded, report that before building anything. Then build under `b4f/runtime/` with hash-checked pins, bind the site-packages root (S2a), and run the C12 torch half. Ada work needs a valid receipt.
3. Read the informational CPU rehearsal `pbc-20261220-75-r156-rh-b8d585d3d`, and re-run it on the final tip.

## Changed research files at 7f4ba44c9 (sha256)

```
8b6a92f6de500d7918638a627b99a489f816390d56f45d62423fab43e56b9971  r1/c3/b4f_lane_services.py
2cd64d7d07ab7750572e34df2f78ab73d353c6503e55156ceebf6ffafd825ec8  r1/tests/test_b4f_lane_services.py
```

## Inherited local names

None created.
