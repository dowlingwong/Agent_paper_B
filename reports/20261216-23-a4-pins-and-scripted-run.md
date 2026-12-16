# compute/20261216-23 — §4A final pins at main 361e40628 and scripted run PASS (tier 2, NO launch)

for: coordinator / science

## Statement

- **Task ID.** `compute/20261216-23` part 2 (P0 first; tier 2 engineering, NO launch). Supersedes the earlier preparation pending Local -21. D.3c stays P2 and untouched.
- **Pause and holder.** Checked first: `PAUSED` absent (`.work-edits/paperbc-flow/PAUSED`); `ENABLED` names session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; `STATE.md` first line says RUNNING under the explicit owner restart of 16 Dec. No pause blocker.
- **Base SHAs at start.** `origin/main` `361e406289eaf037c19d4c19814df537312ee610` (Local -21 accepted); `origin/coord/coordinator` `e348365f93db8833fb95759f921ff5171609a201`; `origin/coord/compute` `5866cfbf90557796cf9a45cd15aaaf3a0f54fbea`.
- **Next action stated before the work.** Follow the 20:44 GO on card -23: deploy final clone state and pins at `361e40628` on the `/work` root, verify on `deepthought2`, adapt and run the scripted test of the real scripts on a test root (service loss/resume, early full resume refused, continuation with first-job pair-hours, limit hit that halts the batch and is not released by acknowledgment, interrupted audit repeat admitted and refused by numbers, published forecast digests, summary without N, publication list without values), update `receipts.json`, preserve the Kev watch, and report.

## Result (five lines)

- **Final pins built and deployed at `361e40628`.** `/work/dwong/pbc-20261216-19-a4/src` is a clean detached clone at `361e406289eaf037c19d4c19814df537312ee610`; `pins-full.json` sha256 `a4206b9c3b194b7edb226b1a975c697a451762089ac871817293532ca11926be`; `pins-first-pair.json` sha256 `6d3c2e75cccb740fd5a1bbff28552d73d140ef369ae6730cc67008f61479ad90` (differs only in `admissible_campaign_ids` (112 vs 2) and `limits.audit_fits` 2240 vs 40); ordered manifest lists `manifest_digests_full.json` sha256 `4ea91be788b2641c9c0c0d3dffc24becf43e977a232a10bf8f3eb7c3f761e4c3` and `manifest_digests_first_pair.json` sha256 `7293965fb6b8d2d6eb90fbef24ca2d7540a60dc048cd4496e03875703c379b10`. `a4_job.py` `70d58eef…`, `lease_runner.py` `409cd588…`, `scripts/run_audit.sh` `de4fc433…`; launch wrapper `d48c9281…` unchanged. No service on the real root and no campaign.
- **No-service checks 35/35 PASS.** `prep_checks_result.json` sha256 `110d6647f7f8be030c696ca5f376f0e809626a6943374df311f70cb8d4d0f807`: both pin files dry-run through the pinned wrapper to 112 and 2 manifests, common manifests equal, first pair `digits_mlp__s11000001:F`, `digits_mlp__s11000001:X`; bindings verify; at-rest `lease:false` record refused; changed binding refused; missing job id refused by API and all six scripts; start checks PASS (free space at least twice remaining need). **`deepthought2` launch wrapper verify PASS** rc 0 (`deepthought2_verify.json` sha256 `5f1c141efb638ec6e65e940b400b02f27afa11697781042d6e7ca624582f89f7`): host `deepthought2`, CPU affinity `80-87` enforced, controller and frozen worker ok.
- **Scripted run of the real scripts PASS 65/65** in fresh `/tmp/pbc-20261216-23h` at `2026-12-16T20:22:21Z` (`result.json` sha256 `724d7125700dd9dcd9adf05c8877ab6380a06a41bac4984a815d303ceadb6050`). Covers first pair with service loss and retry, resume first pair, refused early full resume, continuation with first-job pair-hours (`pair_hours_before`: first `0.001846 h`, resume `0.003898 h`, continuation `0.006403 h`), used root without `pair_hours_before` refused, **search-limit hit**: terminal `355c4b45b7debecf3194645432b0fdd6aaefdd0eee51ef30c2b5e30127d529e2` `stop_class=limit_hit`, batch `SCIENCE_STOP`, `campaigns_completed=0`, and rerun with `--acknowledge-stop` still `SCIENCE_STOP`, `attempts_run=0`, no marker; **interrupted audit**: initial below plan (5 < 60) refused before output, exact 60/60 completes, CPU-bound interruption leaves `BUDGET_STOP` with fits used 1 and CPU 2.038643 s, repeat refused at 59 < 60 fits, state-only hard kill refused, repeat admitted at limit 61 (prior 1 + 60 = 61, `COMPLETE`), repeat refused by 100000 s CPU bound; forecast-digests published in a fixture `coord/coordinator` commit and checked (5 entries, sha256 `e0bc7237e0d36a08200d1fd7250359e599100e9181743d8ba2e676e500174d00`; local-only commit refused); summary without N (`status MISSING`); publication list 97 entries with no sealed files, no outcome values and no terminal-record contents. No real root write, no GPU, no real model or sealed data.
- **Receipts and stage record.** `reports/20261216-23-a4-receipts/receipts.json` updated to the final digests (sha256 `488b05a305d7a37dd511a53214b19774599330afcacd63f9a73808ec6428c66f`); `SHA256SUMS` regenerated with the added `evidence/a4_job_final.py` (`70d58eef…`). Stage v3 fields to fill are listed below; no sentence of the stage v3 draft was found to disagree with the code. **Tier 2; Coordinator technical acceptance owns acceptance; no Science review, PLAN row, signature, limit, comparison, protocol or STOP changed.** D.3c remains P2.

## Every pinned item: old and new digest

| Pinned item | Old digest | New digest |
|---|---|---|
| Code on main | `974f215c081b0fa46dbe215d45f17586ca9c52ef` | `361e406289eaf037c19d4c19814df537312ee610` |
| F released A5 deployment | `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e` | unchanged |
| X reduced context model | `cbab99128070c67ae46f6d6bb0c44a50b265db1062e59c1e49aadd4db2d0bf1d` | unchanged |
| Donor counts, folds | `73b81bbfa75baf4318c0db055dd332542e46371622a589530cf94b47b405a4e4`, `88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984` | unchanged |
| Seed roster file, canonical | `499f677f097167d2e941c700576ca9bc545fd0d41ceeffd267e2d22a39ecfbfb`, `7bf45ec34788bc70fd566bc29f7f6ac0d2467316438a2c2db7405de8d6585b79` | unchanged |
| Proposer GGUF, llama-server | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`, `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609` | unchanged |
| Constants G2 | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` | unchanged |
| Harness | `9bb416805175149eb87b71f28d77530572aa4bce` | unchanged |
| Pin file, all 112 campaigns | `2536f12fb2e40a455228b543525bb74490d6fb55f812c8c9aa51a1ea04f0ecb3` | `a4206b9c3b194b7edb226b1a975c697a451762089ac871817293532ca11926be` |
| Pin file, first pair | `26ed4d2cae12cad5ce384907f9f45e9fd1f545b69dd5ce5904659c95b57208a3` | `6d3c2e75cccb740fd5a1bbff28552d73d140ef369ae6730cc67008f61479ad90` |
| Ordered manifest digests, all (112) | `936b8e0d4c9400154e093da66cf35f2bb626bc6a737dce7cc12f578bb9536c89` | `4ea91be788b2641c9c0c0d3dffc24becf43e977a232a10bf8f3eb7c3f761e4c3` |
| Ordered manifest digests, first pair (2) | `49cf44e5f52004b45bf17a5c1d79d5ba9799bd16b6644c7aba15324ce0039262` | `7293965fb6b8d2d6eb90fbef24ca2d7540a60dc048cd4496e03875703c379b10` |
| Launch wrapper | `d48c928153d417b78bcc02537d2238a6364d4d5cdc574e3cd4b3c49bb2659e1b` | unchanged |
| Lease wrapper | `9e00c86d6727c6c16a82169f113f9384456339de4176374b256ee7ffbcb8a201` | `409cd5882d20d9758a2d709ea1bcd3f2bea867c8866b36df90e9ff92c6300b26` |
| Job entry point (`a4_job.py`) | `fddc8580b529a06bfe3e6b6249a2b3f397ca65f945998d237443e1c4fd3151fe` | `70d58eef76ca9bb7b0b0af2f6d2f41258c7f1169bab49431565bc8932bb62f7a` |
| Start check (`a4_start_check.py`) | `e1e1b2a40475bc339640c333d017870bc5d6ec54acc2db20d82ffa13144f9124` | unchanged |
| `scripts/start_first_pair.sh` | `c4b6eaced7087f1f876bb18fc32084e4ba7dda37fae1a930a347522b5bc48e7d` | unchanged |
| `scripts/start_continuation.sh` | `b48817601fe3373ef866abf655fb2b7bb44611652f5a05be7785d25d4ed2a15d` | unchanged |
| `scripts/resume_after_stop.sh` | `79ab1aeb9c6ae4807ba1091893d5d73411aa27f6f36e88af288b434604e72436` | unchanged |
| `scripts/run_audit.sh` | `115ea1c207b9c2133e704d5ec78da672fde9f93059ccc9181586118a2d59790d` | `de4fc433b576dbddf72ca7d90e6bb47af574e087fb3f0f9bf6b7be427b16f91a` |
| `scripts/run_blinded_summary.sh` | `72b385780d6c219904edadc510e579fa39eca2f584d9f076657fcc6d67835001` | unchanged |
| `scripts/make_publication_list.sh` | `e469a9a0269369546c411b4801e54552d2f402e34d5770dc2f1ad9715277a979` | unchanged |
| `observed.json` | `4fee0fcf7cedf516e21928240a6fd07195e21b384162421c2e1eac6a52ce58f2` | unchanged |
| Output root | `/work/dwong/pbc-20261216-19-a4` | unchanged |

## Stage record v3 fields (double braces)

- `{{limit hit}}` at section 3 point 4: **scripted run attempt 3 PASS 65/65** — `limit_hit_halts_batch` and `limit_hit_ack_does_not_release`; terminal sha256 `355c4b45b7debecf3194645432b0fdd6aaefdd0eee51ef30c2b5e30127d529e2`, `stop_class=limit_hit`, batch `SCIENCE_STOP`; rerun with the exact acknowledgment `SCIENCE_STOP`, `attempts_run=0`, no marker. Evidence `attempt3/result.json` and `scripted_out/04c_*`, `04d_*`; behavior also covered by the planted local tests.
- `{{interrupted audit, two jobs}}` at section 3 point 5: **PASS** — first-pair/resume/continuation `pair_hours_before` recorded (`0.001846`, `0.003898`, `0.006403 h`), used root without it refused; interrupted audit used 1 fit / 2.038643 CPU s (`BUDGET_STOP`), repeat refused at 59 < 60 fits, state-only hard kill refused, repeat admitted at 61-1=60 fits (used 61, `COMPLETE`), CPU-bound repeat refused at 100000 s. Evidence `attempt3/root/audit/*`, `attempt3/start-checks/pair-hours-*`, `scripted_out/06*`.
- `{{digest}}` at section 3 point 6: `receipts.json` sha256 `488b05a305d7a37dd511a53214b19774599330afcacd63f9a73808ec6428c66f`; eight receipts updated to the final digests and published forecast-digests entry sha256 `e0bc7237e0d36a08200d1fd7250359e599100e9181743d8ba2e676e500174d00` (5 entries).
- Section 4 table new values: code on main `361e406289eaf037c19d4c19814df537312ee610` (was `974f215c…`); pin file all `a4206b9c…` (was `2536f12f…`); pin file first pair `6d3c2e75…` (was `26ed4d2c…`); ordered manifest digests all `4ea91be7…` (was `936b8e0d…`), first pair `7293965f…` (was `49cf44e5…`); launch wrapper `d48c9281…` unchanged (was `d48c9281…`), lease wrapper `409cd588…` (was `9e00c86d…`); job entry point `70d58eef…` (was `fddc8580…`), start check `e1e1b2a4…` unchanged.
- Section 7 `{{n of n}}`: **65 of 65 checks PASS** in attempt 3. Attempt 1 (`pbc-20261216-23-final-pins-run`, result sha256 `dbaf24ae119b451eabaecf1943276dc9105302a86a3ad7cd12cfd4cf1d707956`) failed only in test-harness setup (limit-batch was called without `lease_runner`, then fixture coordinator ref was non-fast-forward); attempt 2 (`...-a2`, result sha256 `3389001b41840a25c4c0204641badc75251f52f536e77a2bc4faa0825bb01b3f`) passed 64/65 with one wrong expected-path string (missing `attempts/` prefix); behavior was already correct. Both failures are preserved; no root, pin, service or real data changed between attempts.
- `{{list}}` inputs of the case (suggested, Coordinator decides the final card pins): final `pins-full.json` `a4206b9c…` / `pins-first-pair.json` `6d3c2e75…`, ordered manifest lists `4ea91be7…` / `7293965f…`, `receipts.json` `488b05a3…`, stage record v3, Science ruling v2, compute -17 isolation/provenance evidence (`EVIDENCE_17`), and this report/evidence (attempt 3 result `724d7125…`). Full code is on main `361e40628`.
- **Sentence check.** No sentence in stage v3 was found to disagree with the code after the final pins. The CPU-admission retry mentioned in point 5 remains a separate, unit-tested branch (not a scripted-run scenario). The stage record title/status and `{{...}}` placeholders remain for the Coordinator to fill; the closed A5 forecast disposition (section 8) is still the author's gate and no service was started.

## Evidence and key digests

Evidence is under `reports/20261216-23-a4-pins-and-scripted-run/evidence/` (192 files; `SHA256SUMS` sha256 `997b78065ae9c914a60dc34fa781e0098683a75eda82f9815eb3ce0a792ca833`). Key items:

| Item | SHA-256 |
|---|---|
| `final_update/pins-full.json` | `a4206b9c3b194b7edb226b1a975c697a451762089ac871817293532ca11926be` |
| `final_update/pins-first-pair.json` | `6d3c2e75cccb740fd5a1bbff28552d73d140ef369ae6730cc67008f61479ad90` |
| `final_update/manifest_digests_full.json` | `4ea91be788b2641c9c0c0d3dffc24becf43e977a232a10bf8f3eb7c3f761e4c3` |
| `final_update/manifest_digests_first_pair.json` | `7293965fb6b8d2d6eb90fbef24ca2d7540a60dc048cd4496e03875703c379b10` |
| `final_update/prep_checks_result.json` (35/35 PASS) | `110d6647f7f8be030c696ca5f376f0e809626a6943374df311f70cb8d4d0f807` |
| `final_update/pins_summary.json` | `1ac45d1cff142a8089193895a16ea65f0ee4edc00ca536a908ded2dcc9b06454` |
| `deepthought2_verify.json` (PASS, CPU 80-87 enforced) | `5f1c141efb638ec6e65e940b400b02f27afa11697781042d6e7ca624582f89f7` |
| `attempt3/result.json` (65/65 PASS) | `724d7125700dd9dcd9adf05c8877ab6380a06a41bac4984a815d303ceadb6050` |
| `attempt3/run.log` | `014def424a9ae3fa6cb01863e0f0b1f7daaabd62d48a49c52eddc25fbbaa9d7f` |
| `attempt3/root/forecast-digests.json` | `e0bc7237e0d36a08200d1fd7250359e599100e9181743d8ba2e676e500174d00` |
| `attempt3/root/publication-list.json` (97 entries) | `88f560d93d04309c22bd90c603c372bea0ebd2744c919d7281d9b727bd0e5880` |
| `attempt3/root/summary.json` (`MISSING`, no N) | `43775d9db29aecf997db7d617723513dfab45874859c6b97a4936c7b928bc9ec` |
| `reports/20261216-23-a4-receipts/receipts.json` | `488b05a305d7a37dd511a53214b19774599330afcacd63f9a73808ec6428c66f` |

Real root `/work/dwong/pbc-20261216-19-a4` after this work: `a4_job.py`, `a4_start_check.py`, `donor_counts_by_cell_and_fold.json`, `folds.json`, `launch_wrapper.py`, `lease_runner.py`, `observed.json`, `pins-first-pair.json`, `pins-full.json`, `roster.json`, `scripts`, `src`, `x_model.json`; no `batch-output`, `audit`, `lease-records`, `start-checks`, `publication-list.json`, `forecast-digests.json` or `summary.json`. No service started, no campaign, no audit fit, no protected read.

## State, slots, jobs, next

- **Branch tip.** Delivered on `coord/compute` from the fetched tip `5866cfbf90557796cf9a45cd15aaaf3a0f54fbea` by the commit containing this report; the full delivered SHA is reported in the handoff and advertised ref. No force push.
- **Inherited temporary local name.** `compute-20261209-round155` @ `b787b04b9bc52df53fcedafec55c928a1e639bcf` remains in the assigned worker-home worktree with its old WIP preserved and untouched; remaining dependency: Coordinator collection after acceptance. No other inherited local name; no new local branch. Local branches 20/20; worktrees 321/32 (additions frozen).
- **Report slot.** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` stayed detached at the fetched `coord/compute` tip; existing untracked preparation evidence was preserved and included; no new worktree or branch was created. Remaining dependency: Coordinator acceptance/publication of this report.
- **Remote jobs and journal.** Three remote tmux attempts for card -23 were submitted under stable keys and recorded as intents then submitted: `pbc-20261216-23-final-pins-run` (pane `%0`, pid `2631556`; final_update PASS, scripted attempt 1 failed harness) → output `/tmp/pbc-20261216-23-final-pins-run`; `pbc-20261216-23-final-pins-run-a2` (pane `%0`, pid `2637045`; attempt 2 64/65 one assertion) → `/tmp/pbc-20261216-23-final-pins-run-a2`, base `/tmp/pbc-20261216-23g`; `pbc-20261216-23-final-pins-run-a3` (pane `%0`, pid `2642405`; attempt 3 PASS 65/65) → `/tmp/pbc-20261216-23-final-pins-run-a3`, base `/tmp/pbc-20261216-23h`. All three sessions ended; no tmux session remains on `deepthought`; failed bases `/tmp/pbc-20261216-23f` and `/tmp/pbc-20261216-23g` are preserved. HTCondor has 0 `dwong` jobs.
- **Kev folds watch unchanged.** TASL-7 tmux `pbc-20261216-12-kev-fits-rest26` is alive: **21/27** fits complete (original + 20 in batch), active `f2_lr3e-5_s0`, `used_gpu_s_all_fits=39806` = 11.057 GPU-h of the 20 GPU-h guard. No failure or STOP; selector still waits for 27/27 worker-success fits. No new submission for it.
- **Changed blockers / next.** Card `compute/20261216-23` part 2 is complete and ready for Coordinator technical acceptance; Coordinator fills the stage v3 fields and takes the stage to the single Science queue. No service, campaign or audit starts on the real root before Science ACCEPT and the author's A5 disposition/PLAN row required by stage v3 section 8. Publication to `main` belongs to the Coordinator.
