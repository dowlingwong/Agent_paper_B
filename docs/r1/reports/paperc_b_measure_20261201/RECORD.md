# Paper C measurement (b) — roster complete after one preserved lost-forward re-attempt (compute/20261201-02)

**Task.** `compute/20261201-02` item **Paper C (b) reissue** (and its 05:55 coordinator update): run the
signed reissue, give the exact `-R` restoration and re-attempt timestamps, the first successful proposer
call after restoration, a per-root forward check, and seal/report the roster.
**Base.** `origin/main` `3db9df1aca4f4ba90b2448c4000108cc40fadc11` (the GO base; the reissue was signed on
`236528574`).
**Result: roster complete — 12/12 roots exited `rc=0`, no STOP after the one preserved lost-forward
re-attempt, and the roster seal verifies 14/14.** The run is a Paper C measurement; this record reports
execution metadata only (rc, timestamps, forward status, hashes). It does not read or interpret any
measurement value.

## Authorization and bindings

| Item | Value |
|---|---|
| Signed note | `docs/r1/authorizations/paperc_measure_b_20261127.md`, sha256 `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` |
| Spec | `docs/r1/proposals/PAPERC_MEASURE_B_RUN_SPEC_REISSUE_20261130.json`, sha256 `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f` |
| Attempt id | `20261130T1235Z-a02` |
| Paper checkout | `/ceph/dwong/paperc_measure_b_20261201/paper`, pin `9f8edcc12a313fba89b58c31ead4b6b34982ff72` (roster header) |
| Harness | `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` (roster header) |
| Route | R1: Ada card 2 proposer through the Mac two-hop, `http://127.0.0.1:18095/v1` |
| Driver | `RUN_DRIVER_REATTEMPT.sh` (4,388 bytes; committed here), `taskset` cpuset `0-15`, serial roots |
| Host | deepthought (`/ceph/dwong/paperc_measure_b_20261201`) |

The driver's own start-of-run checks passed: signed venv on `PATH`, spec digest, paper pin and dirty
check, harness pin and dirty check, and `GET /v1/models` on the loopback endpoint. The roster header
records both pins and the spec digest; they match the signed objects.

## The one infrastructure re-attempt

The first attempt of root `digits_mlp:62000` started `2026-12-01T04:04:36Z` and ended
`04:23:40Z` with `rc=1` and `STOP` class `APIConnectionError` (lost Mac-to-deepthought reverse forward;
the Ada proposer and the Mac `-L` leg were alive, deepthought had no `18095` listener). The failed
root's out and scratch are preserved under
`/ceph/dwong/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/{out,scratch}/digits_mlp__s62000`;
the seal copy is under
`/ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/_infra/20261201T0423Z/`. The failed tar is
`a70f36f9f3029ebac640757cd312dc62b81ef4c0428a6e3a6c8638b6a7f5e6f3`, the STOP file
`f7b2d88aa6666124bc7323a73ec98e5209db4707b3fdbef44644b869e1da9e61`. This is an infrastructure
failure under the signed route-R1 clause, not an outcome.

| Event | UTC |
|---|---|
| Failed root 62000 start | `2026-12-01T04:04:36Z` |
| Failed root 62000 stop | `2026-12-01T04:23:40Z` (rc 1, APIConnectionError) |
| `-R` forward restoration (observed `sshd` session 2942266/2942268 owns `127.0.0.1:18095`) | `2026-12-01T04:25:07Z` (host local 05:25:07 CET) |
| Re-attempt start (`REATTEMPT_START` / `ROSTER_START`) | `2026-12-01T04:26:50Z` |
| First root start | `2026-12-01T04:26:51Z` |
| First successful proposer call after restoration (first `POST /v1/chat/completions` 200) | `2026-12-01T04:27:02Z` |
| Root 62000 re-seal | `2026-12-01T04:30:01Z` |

`REATTEMPT.json` records `forward_restored.utc = 2026-12-01T04:27:00Z`, which is **later** than the
driver start and the first root start. It is retained unedited; `FORWARD_TIMELINE.json` (committed here)
records the observed `sshd` session start and the discrepancy. The driver's endpoint check passed at
`04:26:50Z`, and the first proposer call returned 200 at `04:27:02Z`, so the forward was live before
the first root used it.

## Roster and per-root forward check

`ROSTER_DONE` is `2026-12-01T05:25:02Z`. All twelve roots (`digits_mlp` 62000–62005,
`tabular_mlp` 62006–62011) exited `rc=0`; the serial order and per-root timestamps are in
[`PER_ROOT_FORWARD_CHECK.txt`](PER_ROOT_FORWARD_CHECK.txt) and the marker extraction
[`roster_markers.txt`](roster_markers.txt). The first `POST 200` after each root start is 2–13 s, so
the endpoint was live for every root; the 20 s watch (`forward_watch.log`, 95 lines = 94 `200`
samples + the terminal `DRIVER_GONE`) is `200` from its first sample `04:53:08Z` to `DRIVER_GONE` at
`05:25:09Z`, and the pre-watch roots are covered by
the driver's own first `POST 200` (the watch was started later, at `04:53Z`). The earlier
[`PER_ROOT_FORWARD_CHECK_0502Z.txt`](PER_ROOT_FORWARD_CHECK_0502Z.txt) is the mid-run build through
root 62007, kept for provenance; `PER_ROOT_FORWARD_CHECK.txt` is the completed 12-root build.

| Root | Start (UTC) | First POST 200 (UTC) | Done (UTC) | rc |
|---|---|---|---|---|
| digits_mlp:62000 | 04:26:51 | 04:27:02 | 04:30:01 | 0 |
| digits_mlp:62001 | 04:30:02 | 04:30:14 | 04:34:53 | 0 |
| digits_mlp:62002 | 04:34:54 | 04:35:06 | 04:39:02 | 0 |
| digits_mlp:62003 | 04:39:02 | 04:39:14 | 04:43:06 | 0 |
| digits_mlp:62004 | 04:43:07 | 04:43:18 | 04:47:33 | 0 |
| digits_mlp:62005 | 04:47:34 | 04:47:46 | 04:50:45 | 0 |
| tabular_mlp:62006 | 04:50:45 | 04:50:57 | 04:55:27 | 0 |
| tabular_mlp:62007 | 04:55:28 | 04:55:39 | 05:04:52 | 0 |
| tabular_mlp:62008 | 05:04:54 | 05:05:05 | 05:10:33 | 0 |
| tabular_mlp:62009 | 05:10:34 | 05:10:46 | 05:14:39 | 0 |
| tabular_mlp:62010 | 05:14:39 | 05:14:51 | 05:20:53 | 0 |
| tabular_mlp:62011 | 05:20:55 | 05:21:06 | 05:25:01 | 0 |

In [`PER_ROOT_FORWARD_CHECK.txt`](PER_ROOT_FORWARD_CHECK.txt) the `endpoint_near_start` column is the
nearest watch sample by absolute time, so for roots 62009/62010 it can fall a few seconds *before* the
root start (the printed `(4s)` is an absolute distance and carries no sign). The
`first_POST_200_utc` column is the authoritative per-root endpoint check; it is after every start.

## Seal

The canonical seal root is
`/ceph/srv/dwong/paperb/paperc_measure_b/20261130T1235Z-a02/`. Its `SHA256SUMS.txt` has **14**
entries and `sha256sum -c` reports **14/14 OK** ([`SEAL_VERIFY.txt`](SEAL_VERIFY.txt),
[`SEALROOT_SHA256SUMS.txt`](SEALROOT_SHA256SUMS.txt)). The 14 entries are: **11** canonical
completed-root tars (62001–62011), the 62000 re-attempt tar
(`digits_mlp__s62000.reattempt-20261201T0423Z.tar`, sha256 `533f2811…`), the preserved failed 62000
tar and its STOP file. The full roster log
`/ceph/dwong/paperc_measure_b_20261201/roster_reattempt1.log` is **not committed** here because it
carries per-trial result fields; its sha256 is
`ef1a1f8a5c8f6c002daf0397725b7f4f0424c987cc883d391d3f1d9848d649c6`
([`roster_reattempt1.log.sha256`](roster_reattempt1.log.sha256)). The marker extraction committed here
is the metadata-only projection of that log.

## What was not done

- No measurement value was read, summarised or interpreted; only rc, timestamps, forward status,
  paths and hashes.
- No root was re-run beyond the one preserved lost-forward re-attempt of root 62000; no attempt id,
  spec, note, pin or route was changed.
- No G.5 or D.3 job was touched; Ada card 2 was left to the Paper C proposer that the run used.
- The D.3a analysis is a separate unit (`compute/20261201-04`); this record does not touch it.

## Decided alone

- Kept the full roster log on the host and committed a metadata-only marker projection, so the
  record proves timestamps and rc without carrying per-trial result fields.
- Rebuilt the 12-root per-root check from the completed log (the mid-run file stopped at 62007) and
  kept the mid-run file as provenance.
- Left `REATTEMPT.json` unedited and recorded the observed forward-session start in
  `FORWARD_TIMELINE.json`, as the 05:55 coordinator update asked.
- Did not start a second forward watch after `DRIVER_GONE`; the run was complete and the watch had
  already covered the last root.

## Review and next

Independent review of this record (execution metadata, not the measurement's direction) is required.
After acceptance the coordinator can publish the record and local/design can take the sealed roster
under Paper C. **No re-run of C(b) is authorised by this record.**

## Captures

| File | Content |
|---|---|
| `PER_ROOT_FORWARD_CHECK.txt` | completed 12-root check, first `POST 200`, done, rc |
| `PER_ROOT_FORWARD_CHECK_0502Z.txt` | mid-run check through root 62007 (provenance) |
| `roster_markers.txt` | `REATTEMPT_START`, `ROSTER_START`, every `ROOT_START`/`ROOT_DONE`, `ROSTER_DONE` |
| `roster_reattempt1.log.sha256` | sha256 of the full host roster log (not committed) |
| `forward_watch.log` | 20 s `GET /v1/models` samples, `200` then `DRIVER_GONE` |
| `FORWARD_TIMELINE.json` | observed forward session start and the `REATTEMPT.json` discrepancy |
| `REATTEMPT.json` | preserved re-attempt record (unedited) |
| `RUN_DRIVER_REATTEMPT.sh` | the exact driver that ran |
| `SEALROOT_SHA256SUMS.txt` | canonical seal manifest |
| `SEAL_VERIFY.txt` | `sha256sum -c` output, 14/14 OK |
| `per_root_forward_check.py` | the host derivation script; its `OUT` is the preserved mid-run `_infra` path, so the completed 12-root file was produced with the same logic and `OUT` set to the committed path |
