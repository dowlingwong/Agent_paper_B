# local/20261213-01 — P0 recover the gate-wrapper fixes into a clean checkout; matched suite; finish review fixes 1–4

Supersedes the open fix list of local/20261212-02 (fixes 1–4 from review 796e62ca). Planning revision d24a0159efe51d4ca382e2299a9fb592050d93fa
(runbook §2 "Release and gate" items 1–2). Execution authority: main 70ba7fce (HELD). Base for the deliverable: your branch
`local-20261212-02-gate-read-prep` at cc27302671d83bd8e6fde7ea0e3687c641b026cf.

Context: before the migration you had unpushed changes in `agent_paper_B-workers/local/.scratch/gate-read-fixes-20261212`; its Git pointer
is broken (`.git/worktrees/gate-read-fixes-20261212` no longer exists). Logs in `.scratch/gate-read-fixes-evidence-final`: base 143F/28E vs
tip 170F/28E — 27 extra failures, with Git errors because the tip ran without a valid repository. **Do not infer a regression or an
acceptance from that log.**

1. Do NOT repair, delete or clean the broken scratch folder. Create a fresh worktree under `local/.scratch/` from cc273026, copy over only
   the changed files (identify them by content comparison against cc273026; the coordinator saw at least r1/tests/test_d3_gate_output.py,
   docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md, docs/r1/reports/gate_c1_read_prep_20261212/*, plus the wrapper),
   commit, push.
2. Finish fixes 1–4 of review 796e62ca (per-tier split check T0 v1 / T1 v2 without stubbing `_release_record`; operator rules + wrapper
   fetch-before-publish check; receipt hash binding 5cdc1989…/ac08fce0…/18f2fb90… in stage_inputs + build.json; minors).
3. Exercise the real wrapper and release parser on fabricated T0-v1/T1-v2 inputs incl. mixed schemas and negative tests (wrong tier, hash,
   duplicate, missing, stale). Rehearse partial write, interruption and a second checkout on synthetic fixtures; second invocation refused.
4. Matched full suite (`r1/tests`, fresh TMPDIR, LightGBM off path) on base cc273026 and on your tip, both in valid Git checkouts; compare by
   failing test ID. Explain each of the 27 IDs from the migration log (Git-error artefact or real).
Never edit the 11 supersession-pinned files. No test/evaluation read. Push every commit.
Done when: branch tip, matched suite (0 new IDs), worker review accepted, report on coord/local. The coordinator routes tier-E review and
merges only after the author's release ruling lifts the main hold.
