# Compute 20261213-17 Part B — gate step-6 `utility`: **PASS (published; gate attempt 2 complete)**

**for: coordinator** · **Task.** `compute/20261213-17` Part B, final step. Authority: PLAN §10 13 Dec
(d) `R1-GATE-STEP5-ATTEMPT-2`; card line "main = `bd077dba7…` (wdbc_sensitivity published; hash-only
check PASS). Proceed: fetch, verify HEAD == origin/main, then `"$PY" -m r1.c3.d3_gate_output utility`
→ `gate-20261213-a2-utility`. After utility is published the main freeze ends."

## Stated before the work

- **Task ID.** `compute/20261213-17`, utility.
- **Base SHA.** `origin/main` `bd077dba719114170e666fe19bc8405fa4580b07` (wdbc_sensitivity published);
  checkout `HEAD = origin/main = bd077dba7`, clean.
- **Existing work resumed.** Step 5 `d600fb271`, primary `5ecbc539c`, `dup_secondary` `a5833620d` and
  `wdbc_sensitivity` `bd077dba7` were already published; their capture directories are unchanged.
- **Next action.** Run the single authorised `utility` command from the same checkout, verify its
  `SHA256SUMS`, publish `gate-20261213-a2-utility`, report, end the round.

## Result (five lines)

- **PASS: `d3_gate_output utility` rc 0**, `15:09:07–15:09:15Z`; stdout and stderr are both empty;
  no refusal.
- **Published** commit **`e90bcc6a41167dcc6b319efce57dfa27b2ce2493`** on
  **`gate-20261213-a2-utility`**, parent `bd077dba7`; exactly two added files under
  `results/r1/evidence/d3_offline_online_utility/`.
- **`SHA256SUMS` verifies**: `gate_utility.json: OK`; the artifact's sha256 is
  `98788c828cb1d930f863dc51f2ca810151cf641037cf217ed85f764b9220ab10`.
- **`gate_utility.json` was not opened by Compute.** Only its hash and the `SHA256SUMS` check were
  taken; no utility value, arm mean or gate statistic was printed. The primary capture had no
  statistical STOP, so the utility artifact records the non-stopped route.
- **Gate attempt 2 is complete:** step 5 plus all three step-6 captures plus utility are public on
  their transfer branches. The coordinator's hash-only check of `e90bcc6a4` and main fast-forward
  end the main freeze.

## Utility artifact (hashes only; no value)

| File | sha256 |
|---|---|
| `gate_utility.json` | `98788c828cb1d930f863dc51f2ca810151cf641037cf217ed85f764b9220ab10` |
| `SHA256SUMS` | `c890f3cc720a44edb4e7a1fdfdc052d19ab31cb95f6bf6aff0d2a0c8c4d63d14` |

The utility step reads the three committed step-6 captures and the pinned noise/arms-frozen sources;
it writes only the utility artifact and its manifest. Compute did not parse or report its contents.

## Host and job record

| Item | Value |
|---|---|
| Host / user | `deepthought`, `dwong` |
| tmux / journal key | `gate-a2-utility-20261213` (pane `%0`, pid `3541773`); journal `intent` then `submitted` before launch |
| Checkout | `/work/dwong/c3_gate_read_20261212/attempt-02/checkout`, detached at `bd077dba7`, clean |
| Branch / commit | `gate-20261213-a2-utility` @ `e90bcc6a41167dcc6b319efce57dfa27b2ce2493` |
| `ATTEMPT.json` after | `c114eea1…` (`status = utility_published`) |
| Driver | `/work/dwong/c3_gate_read_20261212/gate-a2-utility.sh` sha256 `072e8b2e…`, `bash -n` PASS before launch |
| Success log | `/work/dwong/c3_gate_read_20261212/gate-a2-utility.log` sha256 `7c59bbad…` |
| Timeline (UTC) | 15:09:07 launch · 15:09:11 utility produced · 15:09:15 push done |

## Branch, tests and review

- **Deliverable / evidence branch.** `compute-20261213-17-gate-part-b` @
  **`2d89969c1a27ff46fdf43b142422ea7edde63001`** (this round adds the utility driver, log, empty
  stdout/stderr, `ATTEMPT-02-after-utility.json`, `utility-inventory.json` and a regenerated
  `SHA256SUMS`). `reports/20261213-17-gate-part-b/evidence/SHA256SUMS` sha256
  `1a34fae73cb5371d0588b6a04188b6c31e4ac9f123b681129e72b1af21960007`.
- **Report branch.** `coord/compute`, this report under `reports/`.
- **Tests.** None: no code change; `bash -n` PASS on the new utility driver before launch. The
  wrapper remains the tier-E-accepted `f8ce6a4c…` at `FINAL_MAIN`.
- **Review verdict.** Not a worker-review unit; Compute reports hashes only. The coordinator's
  independent first reader already opened the primary gate report; the utility values remain for the
  coordinator's own record.
- **Matched suite.** Not re-run: only `results/` evidence was added.

## What happens next

1. **Coordinator:** hash-only check of `e90bcc6a4` and fast-forward `main` to it. That publication
   ends the main freeze. Record the `dup_secondary` driver-error deviation as a PLAN row after
   utility (already agreed), and keep the attempt-1 scene and the failed log bound.
2. **Gate attempt 2 is closed at Compute.** No further capture, retry or main push is pending from
   this card. The coordinator's reviewer owns the gate report reading; Compute does not reopen it.
3. **Still blocked / pending:** `compute/20261213-18` (batch GPU conditions C1–C4) is carded but its
   line references do not match current `main`'s `r1/batch` (`wrapper.py` 296 lines, `monitor.py`
   783 lines; no GPU sampling in the current wrapper), so the next round should ask the coordinator
   to rebind it to the integrated tree before starting. `compute/20261213-19` addendum is delivered.

## Decided alone

Used a dedicated utility driver because the shared capture driver only accepts `dup_secondary` and
`wdbc_sensitivity`; the utility output path is `results/r1/evidence/d3_offline_online_utility/`, not
`d8_gate_step6/`. Preflighted the checkout and absence of the utility directory, ran once, and did not
open the artifact. No signed or pinned file was edited and no push to `main` was made.
