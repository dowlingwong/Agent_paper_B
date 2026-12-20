# Published site rules relevant to enforceable GPU isolation · read-only, no contact · 20 Dec 2026

Owner decision B4F-NOCONTACT-20 allows read-only checks of published site rules. The Coordinator (76a2b79d) ran two public web searches and contacted no one. This file records what public sources say and what they **cannot** establish. Science's item 4 requires dated, attributable, host-specific evidence. **None of the material below meets that bar.** It only narrows the questions.

## TOpAS (KIT ETP/GridKa) A100 pool

| Fact (public) | Source | Bearing on isolation |
|---|---|---|
| **Ownership and use:** the hardware is owned by ETP and run by GridKa. ETP jobs have priority, and GridKa jobs backfill **with preemption** | KIT/ETP talks: [HEPiX 2024 (Schnepf)](https://indico.cern.ch/event/1377701/contributions/5896917/attachments/2838161/4960202/HEPiX_2024_Matthias_Schnepf_KIT.pdf), [DESY/KIT talk](https://indico.desy.de/event/44722/contributions/168276/attachments/90960/122754/KIT.pdf) | Eviction or preemption is a **designed** behaviour of the pool, so A100-Q's vacate semantics (V1–V5) and the eviction-as-pause rule matter. Whether ETP flocked jobs can themselves be preempted is not stated |
| **Hardware and scheduling:** TOpAS lists 7 GPU nodes (8× V100, 24× V100S, 24× A100), with a dedicated HTCondor scheduler. ETP jobs arrive by flocking | same | Consistent with the owner's 18:46 reading (3 nodes × 8 A100) |
| **GPU sharing:** an HTCondor setup **sharing GPUs through NVIDIA MPS** was tested successfully | KIT/ETP talk (search result summary) | **A risk to whole-card exclusivity.** Whether MPS sharing is enabled on the A100 nodes today is unknown |

## HTCondor mechanism (vendor and community, not site-specific)

| Fact (public) | Source | Bearing |
|---|---|---|
| **Job-level enforcement on cgroup v2:** HTCondor hides unassigned GPUs from job slots, using a BPF device program that refuses `open` of unassigned GPU devices (\`STARTER_HIDE_GPU_DEVICES\`) | [HTC-EU 2024 cgroups v2 talk](https://indico.cern.ch/event/1386170/contributions/6127752/attachments/2934992/5155304/CgroupsV2%20-%20HTC-EU-24.pdf); [htcondor-users 2024-11](https://www-auth.cs.wisc.edu/lists/htcondor-users/2024-November/msg00037.shtml) | It constrains **other HTCondor jobs** on the node, if enabled and working. It says **nothing about local login sessions, non-HTCondor containers or privileged processes**, which item 4 also requires |
| **Known failure:** the limiter can fail to attach ("could not attach gpu device limiter"), and it interacts with \`GPU_DISCOVERY_EXTRA -not-nested\` | [htcondor-users 2025-10](https://www-auth.cs.wisc.edu/lists/htcondor-users/2025-October/msg00100.shtml), [msg00103](https://www-auth.cs.wisc.edu/lists/htcondor-users/2025-October/msg00103.shtml) | The configured setting does not prove effective enforcement. Effective state must be observed |

## Remaining gaps, unchanged by these sources

1. **TOpAS node policy:** the effective startd configuration on c03-001-167, 175 and 179 (the hide setting, cgroup version, MPS) is unreadable remotely (owner, 18:46). No published page gives it.
2. **Local sessions and privileged paths** on those nodes: not covered by any HTCondor mechanism, and no published site rule found.
3. **Post-release fence and reassignment:** no published rule.
4. **Ada:** a single workstation (8× RTX 6000 Ada, compute mode Default, device nodes 0666). There are no published site rules, and exclusion depends wholly on the administrator reservation, which is held.

Status: **blocked on new evidence.** Under the owner's decision we wait. Idle cards, slot assignment and CPU tests cannot establish isolation. No further web checks are planned unless a specific published source is identified.
