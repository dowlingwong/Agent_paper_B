# Compute handoff evidence · Coordinator receipt · 23:46 CET 19 Dec 2026

Purpose: independent remote evidence for the Compute successor (Claude Opus 5.5 High), whose sandbox cannot see the SSH configuration or tmux. Consume with `git show origin/coord/coordinator:reports/20261219-handoff/<file>`. This is evidence of presence at a point in time only. **It is not launch clearance**, promotes no unknown and authorises no restart or GPU use. All launch gates, STOPs, attempts and authorisations are unchanged.

## 1. Owner readback (verbatim copy)

`owner-readback-2345.txt` is a byte-for-byte copy of the owner's fresh check at 23:45 CET (SHA-256 `8c2dac49ce3671ae23fa994b5ae1449a23cbd1e3d36e81ce60f54587c605c9b2`, 2,042 bytes). The Coordinator read it in full. It contains host names only, with no addresses or routes.

| Custody item (Compute -75 add. 69, e2ac237e7) | Readback 23:45 CET | Status |
|---|---|---|
| deepthought2 tmux `pbc-20261218-63c-continuation` 2646823, lease runner 2646826, wrapper 2646966 | sessions listed; PIDs 2646823 (cont_continuati), 2646826, 2646966 (python3) | present |
| `pbc-20261218-63c-watch-2` 2664232 | listed; 2664232 cont_watch_2.sh | present |
| `pbc-a4c-anchor-2` 2633041 | listed; 2633041 sleep | present |
| Scope `pbc-a4-start_services-20261218T163341Z-2634541.scope`: watchdog 2634620, backstop 2634634, sidecar 2634649, proposer 2634661 | watch JSON: service_scope matches, service_scopes_active 1, services_alive 2; PIDs present (python3 ×3, llama-server) | present (cgroup membership not re-read here) |
| §4A watch state | ts 2026-12-19T22:39:08Z: iteration 181, 451 attempt dirs, 450 complete, 150 pair checks pass, 0 nonpass, 0 retried, 0 stopped terminals, 149 verified pairs, pair-hours 30.354504, return_code null | consistent with Compute's custody |
| HTCondor deepthought2 and deepthought | 0 jobs on each | no queued or running jobs |
| Ada (ucrtasl) | all eight GPUs occupied (memory 6.8–35.2 GB, utilisation 46–94 %) | **no idle card; no GPU use** |

## 2. Coordinator Mac receipt (scoped, read-only)

The Coordinator checked the Mac-side custody items itself at the time below (tmux panes and `ps`; home path abbreviated):

```
Sat Dec 19 23:46:14 CET 2026
pbc-20261218-63c-relay 77734 pane_dead=0
pbc-20261219-76-ada26-mac-8db7b3b1d 61394 pane_dead=0
pbc-4a-space-guard 82640 pane_dead=0
77734 01-06:11:57 /opt/homebrew/Cellar/python@3.14/3.14.5/Frameworks/Python.framework/Versions/3.14/Resources/Python.app/Contents/MacOS/Python -B ~/Documents/agent_paper_B-workers/.co
61394 39:06 bash ~/Documents/agent_paper_B-workers/.compute-supervisor/pbc-20261219-76-ada26-mac-8db7b3b1d/run.sh
82640 07:41:19 python3 -B .work-edits/storage-20261219/section4a_space.py --watch
```

- `pbc-20261218-63c-relay` 77734 and `pbc-4a-space-guard` 82640 are present and alive: §4A relay and storage guard, under existing custody. Leave them as they are.
- `pbc-20261219-76-ada26-mac-8db7b3b1d` 61394 is present and alive: the D.3c Mac suite comparison. Let it finish and record the comparison only (D.3c DEFERRED).

## 3. Not established by this receipt (stay UNKNOWN until checked)

- The Ada receiver 1194027 and the Ada CPU process 2075461 are not in the readback. Their earlier exits (transfer exit 0 with manifest `0bc7a911…`; CPU run 100 passed) stand on the earlier reports only.
- The cgroup membership of the four scope PIDs, and the identity of their start ticks, were not re-read.
- No GPU UUID inventory for Ada GPUs 4–7. The lane-binding fallback still needs `probe.sh` evidence, and **no card is idle now**.

Any future acquisition still needs the locked fresh all-user check under -75 add. 67/68, stage ACCEPT, PLAN and technical acceptance.
