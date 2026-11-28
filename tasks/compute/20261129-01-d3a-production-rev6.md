# compute/20261129-01 — D.3a production records for revision 6 (local's handoff, `coord/local` @ the 23:57 report)

Local's `local/20261128-21` (`local-20261128-21-d3-step8-rev6` @ `dfd3a634`, review ACCEPTED) binds frozen rev 6 (`a3026628…`) and stops before launch:
(1) build a fresh **rev 6 production manifest** and refresh its launch exemplar and all **49 chunk records** with the new manifest digest (keep the rev 5
engineering captures); (2) the scoped chunk command must apply the **CPUs 16–31 affinity** (as the probe and server do), inherited by workers, inside the
20 GiB user scope; (3) the driver must **fail closed** on the signed TASL-2 venv interpreter and package-shim hashes of rev 6 §2, with refusal evidence for a
mismatched pin; (4) use the reviewed endpoint guard (`4196ec47`); keep the production run ID `d3a-prod-20261128-a` unused. Engineering-only checks;
record + fresh review. Local then binds the exact SHA, reruns P10/P11 and the D.3a note goes to the author (P9). Priority: first (G.5 keeps running;
this touches TASL-2's GPU only for short checks: use the lease and never beside a G.5 process on the card).
