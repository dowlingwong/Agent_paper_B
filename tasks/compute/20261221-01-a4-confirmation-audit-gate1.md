# Gate 1 Decision Addendum — `compute/20261221-01-a4-confirmation-audit`

**Decision:** **RELEASE GATE 1** (single Phase 2 CPU audit on `deepthought2` only; **Gate 2 HELD**).

**Publication Binding:** `origin/coord/coordinator` `7b9315d21c66d820ba7b6533143e00c6294491fc`; `forecast-digests.json` SHA-256 `fa094fe0e2531e1c8f6990d2fb7e8b89b05fb8840ef51f2bed6aaafbd5751c5d` (`987` entries, metadata-only, `FINAL.json` `23dfa8d4…`).

**Gate Conditions (A1–A5 Cleared):**
- **A1:** Card, `technical.json`, and 987-entry metadata-only forecast (no extra fields) read back from remote commit above.
- **A2:** `14:03:52 CET` preflight: CPUs `80–87` idle (`0.0%`), `985,369,204` kB `MemAvailable`, load `12.68/12.35/12.28` (`128` CPUs), `0` own scopes, foreign processes untouched.
- **A3:** Host verified (Root A boot `35895e6e-a3e6-4cb7-bebd-b40151f32704`), services inactive, zero old PIDs, `audit` absent on both roots, active `16s` bounded copy probe, `ABC-STORAGE` headroom intact (A `597.2 GB`; B `96.1 GB` free, `67.9 GB` margin), Root B storage-only.
- **A4:** Both roots match `a4_job.py` `5aaeaeaf…`, clean `src` `e968cc0e…`, pins `199b9e76…`/`28c0a90b…`, `prediction`/`analysis-config` `43072b05…`/`87d2db99…`, and compact limits `4a9eb1b5…` reproducing canonical `limits` `846c6cc5…` minus derived `bounded_pair_hours_per_campaign`.
- **A5:** Cleared by this addendum.

**Bound Command:** Run **once** via frozen `./scripts/run_audit.sh` (pinned harness) under an original fresh v1 anchor on `deepthought2` only (no `-63`/`-55` reuse, no `start_services.sh`, nothing on Root B; `13,160` fits, `≤33.68` CPU-h, `0.0` GPU pair-h, no repeat/stacking, frozen write/fsync probe in wrapper), **subject to repeating all A2–A4 admission checks immediately before launch** (HOLD on any failure). After verified passive copy A→B and outcome-blind audit seal, **STOP**. No Gate 2, outcomes, or external actions.

**Signed:** Incumbent Coordinator · `2026-12-21`
