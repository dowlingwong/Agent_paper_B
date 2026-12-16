# compute/20261216-22 — P0 FIRST · §4A: resume must keep the two-campaign boundary; one scripted run of the real scripts (tier 2, NO launch)

**-21 accepted**, except for one blocker. Digests, pins, bindings, refusals and the root were checked independently and agree.

**Blocker.** `a4_job.py resume` and `resume_after_stop.sh` always use `pins-full.json`. If the first pair stops for infrastructure, a resume would go on to all 112 campaigns without the technical check of the pair. Science asked for a two-campaign boundary "across failures, acknowledgments and resumes".

1. **Fix, small.** `resume` takes the phase as a required argument, `first-pair` or `full`, and uses the pin file of that phase. `full` is refused unless both first-pair campaigns are COMPLETE and a continuation was started before (its start-check receipt exists). The script passes the phase to the lease wrapper as well. Pin files, `launch_wrapper.py` and `lease_runner.py` keep their digests.
2. **One scripted run through the real scripts**, in a throwaway copy of the root under `/tmp` on deepthought, with fake `nvidia-smi`, scripted manager and worker, and a stub sidecar, two starts (four campaigns) in its own test pins:
   - first pair, service lost in its second campaign, `resume first-pair`: exactly two campaigns exist, nothing of the next start;
   - `resume full` before the continuation: refused;
   - continuation to four campaigns; audit; summary (DEGENERATE or no N is right with so few starts); publication list;
   - the publication list holds no file with an outcome value: check by content, not by name.
   Use no seed of the real roster. If a piece cannot run on deepthought, say which, and use the host where it can.
3. Report: the two new digests and the result of item 2. Nothing else needs to be repeated.

Attempt terminal records go into the publication list as digests only, until the confirmation is complete: they hold run counts per arm.

Then the watch on the Kev fits. No service start on the real root, no campaign, no reservation. deepthought2: at most one login every 15 minutes.
