# D.3c 144-campaign search + terminal-audit projection (audit-inclusive)

**Task.** `compute/20261213-10` (D.3c production preparation, R3 Tier-E item (c)).  
**Authority.** Engineering calculation from the published smoke projection; no production launch, no protected read.  
**Source projection.** `docs/r1/reports/d3c_smoke_20261215/D3C_144_CAMPAIGN_PROJECTION_20261215.md` sha256 `f5051ff18471f2a8147751f343c6967455c3d9e42dceb8d31704c838f0a73955`; `projection.json` sha256 `282cce4c61d21e023c1788aa5dd219b3b12a90efb805e8e2f78d9583adae69db` on `origin/coord/compute` `reports/20261215-10-projection-preflight/evidence/`.

## Result

- C6 adds **16.9321 worker GPU-h** if every campaign has distinct start/final trees (2,880 audit runs: 10 start + 10 final per campaign), and **8.4660 worker GPU-h** if every start equals its final (1,440 audit runs, 10 reused per campaign). Per-node added worker GPU-h (all distinct): CIFAR-10 1.844133, FashionMNIST 3.542427, Breakout 11.545547.
- **Audit-inclusive central projection: 86.15–111.54 GPU-h** (search 77.68 + audit worker-only 8.47–16.93 = 86.15–94.61; if both TASL-2 worker and idle TASL-7 proposer leases are held during serial audits: 94.61–111.54).
- **Lower (one launch staging) audit-inclusive projection: 70.36–95.75 GPU-h** (worker-only 70.36–78.82; both leases 78.82–95.75).
- **Stress sensitivity (full 80-call cap, all-Breakout search speed): 142.21–167.60 GPU-h** (worker-only 142.21–150.67; both leases 150.67–167.60). It exceeds 150 GPU-h for all-distinct audits even worker-only (150.67) and for both-leases audits in either reuse case.
- **Reporting line = max(150, reviewed central) = 150 GPU-h** (report and continue, not a STOP; notify the author at first crossing). Use the both-leases column until a reviewed schedule establishes that the TASL-7 proposer lease is released during serial audits.

## Method and assumptions

C6 audits each campaign start tree and final tree on the 10 matched C9 audit seeds (`r1/c3/d3c_audit.py`): when start and final `code_state_sha256` are equal, the 10 start-tree audit runs are reused as final (10 runs); otherwise 10 start + 10 final (20 runs). Each audit run is a full worker run at the node run time used in the published projection (`mlab_cifar10` 6.9155 s, `mlgym_fmnist` 13.2841 s, `mlgym_breakout_minatar` 43.2958 s; 48 campaigns per node). Audit placement: both start and final audits on the TASL-2 worker card, serially with no simultaneous training, same node environment and GPU hardware class; the TASL-7 proposer does no audits (any TASL-7 audit path needs the three cross-host checks and a reviewed placement/lease binding). Worker-only column counts TASL-2 only; both-leases column adds an idle TASL-7 proposer lease held during the same serial audit time. Estimates omit additional infrastructure losses/retries and are not audit measurements; verification charges are already inside search campaign charges.

## Table (GPU-h)

| Search scenario | Before audits | Audit assumption | Worker only during audits | Both leases during audits |
|---|---:|---|---:|---:|
| Lower, one staging period | 61.89 | All unchanged / all distinct | 78.82 | 95.75 |
| Central search, full audit allowance | 77.68 | All distinct (all unchanged = half of audit add) | 94.61 | 111.54 |
| Stress: full calls at Breakout speed | 133.74 | All distinct (all unchanged = half of audit add) | 150.67 | 167.60 |

Full bounds including all-unchanged reuse are in `audit_inclusive_projection.json`.

