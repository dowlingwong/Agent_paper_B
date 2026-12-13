# compute/20261213-13 — budget pilot readiness on Ada (engineering, non-evidence; no pilot campaign)

For the pilot declaration (writer -17/-20; review 4aea6e2f8): (1) deployment manifest for gemma4_31b proposer + frozen A5 Kev sidecar on Ada
RTX 6000 (one card per lane, two lanes; R1-CARD-SHARE; never touch other users' processes); (2) repeatability and isolation trials on two
cleared lanes (sentinel invisibility, device occupancy, cancel isolation) on non-evidence fixtures; (3) the real-harness four-charge verify test
at W=5; (4) a measured cost model (per-run, per-call, idle; p99 reservation per root) on non-evidence trials; (5) seed registry + collision
receipt for 56 fresh T0 roots disjoint from D.3 and Paper C. Engineering GPU use ≤ 4 GPU-h, reported. Report the pins for the declaration table.
Order: after D.3c launch work (-10) and C1 phase B (-09).

## 13 Dec ~19:05 — scheduler accepted for pilot use with launch condition P1 (tier-E a4eaa543 §10; C1–C4 code on main f30321feb, INERT)
P1: the pilot must NOT override the scheduler's card-admission check. During C1 all eight Ada cards carried a foreign compute app (the probe used
a visibility-only override, accepted as an engineering deviation only). Readiness must therefore show EITHER two cards with no foreign process
at admission time (and how they are reserved), OR a reviewed card-sharing admission rule implementing R1-CARD-SHARE (free-memory floor, foreign
process recorded, isolation proof) — the latter as code + tests + tier-E before the pilot. Report Ada occupancy over a few observations.
The launch note must declare: BATCH_GPU_HOURS unset, one card per lane, 65 GPU-h ceiling, the one-sided charge check, unchecked driver-reported
resources. Evidence-stage items (scheduler charge source, resource cross-check, two-sided charge check) remain open — not needed for the pilot.
