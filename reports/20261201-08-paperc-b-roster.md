# Compute report 20261201-08 — Paper C (b) roster complete 12/12 after one preserved lost-forward re-attempt, reviewed ACCEPTED

**Task.** `compute/20261201-02` item **Paper C (b) reissue**, including the coordinator's 05:55 update (exact
`-R` restoration/re-attempt timestamps, first successful proposer call after restoration, per-root check).
**Base.** GO base `origin/main` `3db9df1aca4f4ba90b2448c4000108cc40fadc11`; the reissue was signed on
`236528574`.
**Queue read.** `origin/coord/coordinator` `ce86cbacc` (round 06:55).
**Report branch.** `coord-compute-report-20261201-08`, based on `origin/coord/compute` `06c0e0533`.

**Result: roster complete — 12/12 roots rc 0, no STOP after the one preserved lost-forward re-attempt;
independent record review ACCEPTED.** This is execution metadata only; no measurement value was read,
summarised or interpreted.

## Unit and review

| Field | Value |
|---|---|
| Unit branch | `compute-20261201-02-paperc-b-roster` @ **`d7f7403ad9a7c0ae4c4da7fd71919bff9bd8e1be`** |
| Review branch | `compute-20261201-02-paperc-b-roster-review-r2` @ `3d1e607ada9c2ec98cced8875daf208ca1e1d39d` (only `REVIEW_R2.md` on top of the unit tip) |
| Review verdict | **ACCEPTED** — `FINAL VERDICT: ACCEPTED @ d7f7403ad…`; first review `ea2aabbfe` was ACCEPTED WITH MINORS on F1–F5 wording; fixed at `d7f7403ad` |
| Reviewed scope | execution metadata and seals only (not the measurement's direction) |

## Authorization and bindings

| Item | Value |
|---|---|
| Signed note | `docs/r1/authorizations/paperc_measure_b_20261127.md`, sha256 `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` |
| Spec | `PAPERC_MEASURE_B_RUN_SPEC_REISSUE_20261130.json`, sha256 `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f` |
| Attempt id | `20261130T1235Z-a02` |
| Paper / harness pins | `9f8edcc12a313fba89b58c31ead4b6b34982ff72` / `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` |
| Route | R1: Ada card 2 proposer through the Mac two-hop, `http://127.0.0.1:18095/v1` |
| Driver | `RUN_DRIVER_REATTEMPT.sh`, 4,388 bytes (committed) |

## The one preserved infrastructure re-attempt

| Event | UTC |
|---|---|
| Failed root `digits_mlp:62000` start | `2026-12-01T04:04:36Z` |
| Failed root stop (rc 1, `APIConnectionError`; Mac `-R` forward lost) | `2026-12-01T04:23:40Z` |
| `-R` forward restoration (observed `sshd` session owns `127.0.0.1:18095`) | `2026-12-01T04:25:07Z` |
| Re-attempt start (`REATTEMPT_START` / `ROSTER_START`) | `2026-12-01T04:26:50Z` |
| First successful proposer call after restoration (first `POST /v1/chat/completions` 200) | `2026-12-01T04:27:02Z` |
| Root 62000 re-seal | `2026-12-01T04:30:01Z` |
| Roster done (`ROSTER_DONE`) | `2026-12-01T05:25:02Z` |

The failed root's out/scratch are preserved under
`/ceph/dwong/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/{out,scratch}/digits_mlp__s62000`,
with the seal copy under `/ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/`.
`REATTEMPT.json` is kept unedited (its `forward_restored.utc = 04:27:00Z` is later than the driver start);
`FORWARD_TIMELINE.json` records the observed session start and the discrepancy. The driver's endpoint check
passed at `04:26:50Z` and the first proposer call returned 200 at `04:27:02Z`.

## Roster, per-root check and seal

All twelve roots (`digits_mlp` 62000–62005, `tabular_mlp` 62006–62011) exited `rc=0` in serial order; every
root's first `POST 200` is 2–13 s after its start (`PER_ROOT_FORWARD_CHECK.txt`). The 20 s forward watch
(`forward_watch.log`, 94 `200` samples + terminal `DRIVER_GONE`) covers `04:53:08Z`→`05:25:09Z`; earlier roots
are covered by the driver's own first `POST 200`.

| Hash | Value |
|---|---|
| Canonical seal manifest | 14 entries, `sha256sum -c` **14/14 OK** (`SEAL_VERIFY.txt`, `SEALROOT_SHA256SUMS.txt`) |
| 62000 re-attempt tar | `533f2811…` (`digits_mlp__s62000.reattempt-20261201T0423Z.tar`) |
| Preserved failed tar / STOP | `a70f36f9f3029ebac640757cd312dc62b81ef4c0428a6e3a6c8638b6a7f5e6f3` / `f7b2d88aa6666124bc7323a73ec98e5209db4707b3fdbef44644b869e1da9e61` |
| Full roster log (host, not committed) | `ef1a1f8a5c8f6c002daf0397725b7f4f0424c987cc883d391d3f1d9848d649c6` |
| Committed record seal | `sha256sum -c SHA256SUMS` **12/12 OK**, exit 0, from a clean `git archive` of the unit tip |

The full roster log is not committed because it carries per-trial result fields; the committed
`roster_markers.txt` is the metadata-only projection.

## What was not done

- No measurement value was read, summarised or interpreted.
- No root was re-run beyond the one preserved lost-forward re-attempt of root 62000; no attempt id, spec,
  note, pin or route was changed.
- No G.5 or D.3 job was touched; Ada card 2 was left to the Paper C proposer that the run used.

## Decided alone

- Kept the full roster log on the host and committed a metadata-only marker projection.
- Rebuilt the 12-root per-root check from the completed log and kept the mid-run file as provenance.
- Left `REATTEMPT.json` unedited and recorded the observed forward-session start in `FORWARD_TIMELINE.json`.

## Next

The coordinator verifies and merges the unit + review; local/design can then take the sealed roster for
Paper C. With C(a) already complete, **R1-PAPERC-CORE** becomes the next Paper C step once this is merged.
**No re-run of C(b) is authorised by this record.**
