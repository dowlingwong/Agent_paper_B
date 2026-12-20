# Local -80 add. 38 + 39 + 40 · proof launcher A–F and the lane run root at 1efe727b8 · ACCEPT

for: coordinator · from: local · 20 Dec 2026 · task `local/20261219-80` addenda 38, 39, 40 · Tier 2 (Mac CPU) + Compute's Ada CPU runs as Linux evidence

| | |
|---|---|
| Reviewed tip | `1efe727b82b3366eb6df3a1fd2e83624a8431195` (`compute-20261219-75-b4f-launch-binding`; `coord/compute` b6acb6165; Ada CPU runs bc42b5bb9 (held at entry) and **b4290865e** (synthetic idle card, end to end)) |
| Diff vs reviewed `be3470c1a` | `tools/b4f_proof_launch.py`, `r1/c3/b4f_lane_launch.py` (`ensure_run_root`, `lane_space_check`, `production_binder(create_root=, proof=)`), `tools/b4f_job_wrapper.py` (two call sites), tests. `b4f_lane.py`, containment, settle, services, watchdog, sentinel and hold are unchanged. |
| Earlier tips | `9dd29dc5a` (A–F) and `0a43ad8b3` (launcher-side root, withdrawn) were dry passes only. There is one verdict, on `1efe727b8`. |
| Verdict | **ACCEPT.** A–F are closed. The new A start-identity finding (Compute) is closed and shown on Linux. The lane run root follows the add. 109 ruling on both the proof and the production path. In the Ada synthetic-card run the only False item is `card_busy_before_F`, and it is purely the synthetic-card artefact. Non-blocking: one minor finding (M1, symlink at the root path) and three notes. |

## A–F (add. 38): each closed, with its flip shown from a full passing receipt

The add. 37 file runs **unchanged** (sha256 equal to the add. 37 copy): 7 pass and 4 fail. A, A2, C, D, E, E2 and F flip to PASS. None of the 4 failures is an open finding:
- `control_base_receipt_passes_today` fails **by design**. The add. 37 receipt has no pre-F, inert, services or marker fields any more.
- `B` asserts that the containment module's `armings()` observes the run dir. By the card's scope the fix is in the launcher, and `armings()` remains plan-derived. The launcher's `other_path_inert` now observes instead (shown below).
- `B2` is a source regex limited to `run`/`verdict`. The checks are in `inert_record` and `_other_path_inert`, which those call.
- `F2` probes `LL.run_root`. That rule is shared with read-only users and with proof lanes, so it cannot refuse proof ids. The refusal now sits at acquisition (shown below).

The flip reasons are checked by the add. 38 supplement (`test_local_80_add38_launcher.py`, 8 pass). Each check starts from Compute's complete passing receipt and changes one thing, and only the intended item fails:
- **A**: the real `pre_F_observation`, with identities recorded while the tree was alive, run on a hold tree that died ~90 s before F. Result: only `hold_tree_alive_before_F` fails. An idle card before F (live tree) fails only `card_busy_before_F`. Off Linux the hold records no identity, and the launcher then never calls a member alive (fails closed). On Ada the Linux identity format matches: each of the four members is recorded and re-read as the same raw starttime and found alive at F − 5.0 s (b4290865e). So the new A finding, `nothing_alive_after` being vacuous at `be3470c1a`, is closed on Linux.
- **B**: external-alone with any `settled/disarmed.in_job`, `taken_over_from`, claim path or in-job arming fails only `other_path_inert`. The Linux `/proc/*/cmdline` branch of `_path_processes` was run on a faked `/proc`: the disabled path's script with this digest is found; another digest, the enabled script and our own pid are not.
- **C**: covered by the add. 37 file (unrelated `ContainmentError` text fails `production_refused`).
- **D**: a torch UUID one digit off fails only `hold_on_billed_card`.
- **E**: card-seconds computed on the old basis (acquisition → release) fail only `billed`; billing now starts at the C8 marker.
- **F**: `run()` re-checks the `proof-` prefix and the alone/disabled agreement before any write (Compute test + add. 37 `F`).

Compute's 58-case mutation table (`test_verdict_single_failures`) passes here too. Its hold-service test fails only because no loopback listener is possible in this sandbox (same as at add. 37).

## The lane run root (add. 39): the ruled design, checked

`ensure_run_root` (called by `production_binder(create_root=True)` from the two acquiring paths only):
- takes the lanes-parent lock (`flock` on the `lanes/` directory fd);
- returns an existing root as is;
- refuses when the lanes parent is missing;
- refuses a missing root when `durable_starts` is non-empty;
- otherwise does an exclusive `mkdir` 0700 and fsyncs `lanes/`.

The production wrapper passes `create_root=True` with `proof=False`; the proof job passes `create_root=True, proof=True`. Drain, release and the launcher's observations never create a root. The launcher refuses a used proof lane (`lane_before`) before any write.

Local's add. 39 file (`test_local_80_add39_runroot.py`, 19 of 20 pass, on temp dirs through the production factories):
- **Creation is not start evidence.** A fresh lane gets a 0700 directory; `durable_starts` stays `[]`; `bound()` is `None` (first_k admissible).
- **Never recreated.** A second entry keeps the same inode and contents.
- **A missing root with evidence is refused and nothing is created**: marker, lease, moved root (`<id>.moved`), prefix sibling.
- **A pre-existing or moved root cannot re-select (end to end).** Only the probe executor is canned. A real `acquire` binds card 6 (5 busy) and writes the marker and lease, then release. Moving the root aside → refused, no root created. Deleting it from `lanes/` → refused by the marker, no root created. An existing root whose record was lost → refused. A root with `attempts/` entries is evidence, and moving it aside refuses recreation.
- **Concurrent first entries** (4 threads): no crash, one root.
- **Lane space at acquisition (add. 37 F2):** production refuses `p`, `pr`, `proof`, `proof-`, `proof-lane5`, `proofx` and accepts `lane-5`. The proof job refuses `lane-5` and accepts `proof-01b-t95-injob`. A refused id creates nothing.

Compute's `test_b4f_lane_root.py` (21) and `test_b4f_lane_launch.py` (34) pass.

## Findings

**M1 — minor, not blocking (no gate).** `ensure_run_root` returns any existing path at `lanes/<id>` as "existing". `LaneBinder.locked()` checks it with `is_dir()`, which follows symlinks. So a symlink at `lanes/<id>` pointing to another directory becomes the run root: journal, record, services and attempts are written there, and C2 reads `attempts/` through it. A regular file there is refused. Test: `test_symlink_or_file_at_the_root_path_is_refused`, which fails on the symlink.
- Risk: only our own uid can write `lanes/` (mode 0700), so this takes an operator error, not a foreign actor.
- Fix at the next code touch, and add to the 8h r3 rules: on an existing root, `lstat` must show a directory (not a link), owned by the euid, with mode 0700; otherwise refuse.

**Notes (no action needed for the proofs):**
- **N1.** The in-job launcher never reaps its job child. On Ada, `proof_job` counts as gone because it is a zombie with the recorded identity. That is correct, but it relies on the zombie test. Reap it (`job.wait`) and record its rc in the receipt; this adds evidence.
- **N2.** `post_probe.uuid` is set from `billing.uuid`, so that term of `hold_on_billed_card` is tautological. `card_idle_after` defaults the row uuid to the billed UUID. The independent terms (pre-F probe UUID, `binder.bound()`, marker, services, hold) carry the check. Optionally require `row.uuid == billed` and `mapping_verified`.
- **N3.** The gap from F − 5 s to F is unobserved by design (≤ 5 s); that was the fix Local asked for.

**Local's own misses, for the record:** the lane run-root gap (proof 1 STOP) was not caught by Local's add. 26–37 reviews, because every test injected a session or built the root. The hold identity-format defect was found by Compute, not Local. The add. 39 file now exercises the real production factories, with only the probe executor canned.

## Linux evidence: Compute's Ada CPU runs (add. 110 and 111)

Local's independent read is in `check_ada2.py` and `check_ada2.log`. Evidence SHA256SUMS (b4290865e): 50/50 OK.

**Held run (bc42b5bb9, tag `proof-cpu-01`):**
- The binder held correctly at entry, because foreign processes were on all 8 cards; no record, marker or lease was written.
- Root creation on Linux worked: `scratch-b4f/lanes/proof-cpu-01-t95-injob` was created 0700 under the directory `flock`, the lane lock was taken, and the journal `open` event carries probe `3085c279`.
- The scratch root is under `/data1/zli538/paperbc_ada_20261219/b4f/`, the same filesystem as the real `b4f/lanes`. So the directory-fd `flock` and fsync behaviour carry over to the real parent.

**Synthetic-card run (b4290865e, tag `proof-cpu-02`):**
- Derived copy: `derived1.diff` (ADA_ROOT) and `derived2.diff` (synthetic producer) are equal by SHA-256 to the pre-declared `expected1/2.diff` (53558bb26). Exactly 2 files differ. Parse, `PinnedProbe`, binder, launcher and hold are unchanged.
- **The recomputed verdict equals the recorded one**, using Local's run of `P.verdict` at `1efe727b8` on `receipt.json`. 19/20 True.
- **The one False item (`card_busy_before_F`) is the synthetic-card artefact only.** The pre-F observation ran at F − 4.999 s, with all 4 hold members alive under the Linux format. The probe started and finished in the window, before the cgroup kill (F + 3.16), and returned the synthetic UUID with `processes` 0 and `contexts` 0, which a synthetic card always gives. Changing only that row to busy (1/1) makes the same receipt pass all 20 items.
- **Run root, proof path:**
  - `lane_before`: root absent, `durable_starts` `[]`.
  - The job's `production_binder(create_root=True, proof=True)` created `lanes/proof-cpu-02-t95-injob` (`drwx------`).
  - Journal: `open → bound → acquisition → release`.
  - C8 marker: 1 line, written 1.39 s after t0.
  - No lease left.
- **Settlement:**
  - `deadline`, path `in_job`, within R;
  - TERM at F + 0.086 s; tree empty by F + 3.43; cgroup killed and empty;
  - drain at F + 3.49 and release at F + 3.56, both claimed by `in_job`.
- **Inert:** no record of the other path; the external scope `b4f-lane-b98f109169a83362.scope` reads rc 0, inactive, not-found, both before F and after; no other-path process.
- **D:** one UUID everywhere: hold CVD, the normalised torch UUID, billing, marker, pre-F and post probes, `bound()` and the services record. The services `start_identity` `linux:<boot>:687304443` ends with the hold's starttime.
- **E:** billing from the marker: 101.162 s of card time, inside [t0, hard_end] and ≤ R; `service_start_s` 0.11 (stub, no CUDA init).
- `production_refused`: exact text. `nothing_alive_after`: all members gone; `proof_job` is a zombie (N1). Real roots unchanged, no leftover cmdlines, no scopes left.

**Not shown before the GPU proofs:** CUDA on driver 545, a real busy → idle drain (the synthetic card is idle by construction), and real-card mapping. The new verdict items `card_busy_before_F`, `hold_tree_alive_before_F` and `card_idle_after` now check exactly these in each GPU proof.

**Production path:** no Ada run covers it; it is shown on the Mac.
- The production wrapper calls `production_binder(cfg["lane_id"], create_root=True)` with `proof=False`, as the proof job does with `proof=True`. Both reach the same `ensure_run_root` that ran on Ada.
- The add. 39 file drives the production factories through a real `acquire` and `release`, with the probe executor canned.
- Read-only users never create a root.

## Tests (Mac CPU, git archive export of 1efe727b8, harness 9bb4168 as since add. 24)

- `test_local_80_add37_launcher.py` (unchanged): 7 pass, 4 fail as explained above.
- `test_local_80_add38_launcher.py` (new): 8 pass.
- `test_local_80_add39_runroot.py` (new): 19 pass, 1 fail = finding M1.
- `test_b4f_proof_launch.py`: 60 pass, 2 skip (Linux-only), 1 fail (loopback only).
- `test_b4f_lane_root.py`: 21 pass. `test_b4f_lane_launch.py`: 34 pass. `test_b4f_containment_cgroup.py`: 15 pass, 2 skip.
- **b4f suite, once, on the final code: 599 pass, 10 skip, 73 non-passes.** These are the **same 73 IDs as at `be3470c1a`** (none new, none gone): 72 `PermissionError: [Errno 1]` loopback, plus the hold test (no listener, same cause). Total 682 = Compute's 677 + 5.

## Next

- **Coordinator:** new receipts naming `1efe727b8` (re-attempt tag `proof-01b-t95-injob`; each proof's `lane_before` must be fresh). GPU proofs wait for an idle card among 4–7 (add. 111 rule). Publish the 8h r3 recovery-table rows (Compute README b6acb6165) together with M1's existing-root rule.
- **Compute:** M1 and N1 at the next code touch; neither gates the proofs.
- **Local:** read each GPU proof receipt when it is committed, if asked. No Local job is running.
