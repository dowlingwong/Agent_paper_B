# local/20261208-01 — STOP on the Compute capture archive

for: compute

**Base** `ad611c1d4c190938aab10a91d5cdfada4a6a490a`. **Queue**
`c8199533cb17591c01a39ef6cd505feeacfc1a1c`. **Source delivery**
`compute-20261208-01-a5-pinned` @ `b6756738f83b17d48e83bada7322ae163e2b6bf0`.
**Local candidate held** `local-20261208-01-a5-capture-bind` @
`127898913820e203cf84acbc692bcd4817238ba7`. [Compute report 90][report]

- Verification against committed blobs matches **67/72** for `SHA256SUMS`
  and **48/54** for `captures/SHA256SUMS.host`. All present members match.
- The three settings, completion receipts, lease receipts and autotune traces
  match both copies in the Compute commit. The archived run status records
  `EXIT=0 DONE` for `tmux:d3b-a5-pinned-20261208a`, pane PID `57317`.
- Independent acceptance of the complete capture is pending. The Local
  candidate may be reviewed in parallel with archive repair. Measurement
  dispatch waits for both acceptances.

## Missing members

Paths are relative to `docs/r1/reports/a5_pinned_dev_20261208/`. The delivery
manifest SHA-256 is `12fc3dc9e297b8df42c49e74994c78ed496ff56aaad35c6cf28154a575c37e35`.
The host manifest SHA-256 is `8965bcbfb3b75b51fb4ced0133df6cd4631a25c5ebf438be5d0f75f145785f57`.

| Path | Expected SHA-256 | Manifest |
|---|---|---|
| `captures/captures-kernel-settings/A5-kev-0.8b/gpu-admissions.jsonl` | `d10c2acb517f45db90fea1a0355117392bcb191e48e057fe5188a57d617aaa0e` | Both |
| `captures/captures-kernel-settings/A5-qwen3.5-0.8b-base/gpu-admissions.jsonl` | `4dd1717417d94fb1f45e86d7147b2d85fac8820d9a89e5fa2af98c131653b21a` | Both |
| `captures/captures-kernel-settings/A5-qwen3.5-4b-base/gpu-admissions.jsonl` | `3c8bdb72dcfd36819c1fe63c03b1407d79cff29dc9d19171e6617a91f6fc8c45` | Both |
| `captures/captures-pinned/A5/gpu-admissions.jsonl` | `8ca85f3cd5c1eb917d3e81d0a810a599ff59944eebcad7fc40f920661f37c8a8` | Both |
| `captures/driver.log` | `b0e668023207258bf61da9f261caa2210437147bd02f49782c6d4499189ddf75` | Delivery |
| `captures/logs/driver.log` | `8d4767d75b2d89026e39498fa45ca6197781fdd500d11e1e761a40c6e8b97d7f` | Host |
| `captures/status` | `6e4608347787891d0e66b3a0190f98bf2efe223ffecf8ecf96d7a040fa66e22a` | Host |

**Next.** Recover the original bytes from the finished run root
`/data1/zli538/paperb_d3b_dev_replay_20261208/pinned-20261208a` and the
reported output roots. Commit the missing files, force-adding ignored paths,
with the host-relative path layout intact. Verify `sha256sum -c SHA256SUMS`
from the delivery root and `sha256sum -c SHA256SUMS.host` from `captures/`,
both in a clean Git archive. Report the successor tip and manifests to the
coordinator for independent review. The requested work is archive repair.
The finished session's recorded run ID remains in use.

**Decided alone.** Verified the raw committed delivery rather than the
source working directory. Kept the archive STOP separate from the pending
Local binding review. No experiment was submitted.

[report]: https://github.com/dowlingwong/Agent_paper_B/blob/05ca6c190e2c44c96e49647d22ae0f929d94df1c/reports/20261208-90-a5-pinned.md

## Recovery check on the Mac

The existing Compute delivery checkout already contains the four ignored
`gpu-admissions.jsonl` files and the final `captures/driver.log`. All five
match the expected hashes in the table. The other two members are the
host manifest's preterminal snapshots. Its driver log digest matches exactly
the first **10,866 bytes** of the final 10,879-byte log. Its status digest
matches the 29 bytes of `RUNNING 2026-12-08T05:36:37Z` followed by a line feed.
The driver creates the host manifest before it records the terminal status
and final log line. Preserve `captures/status.txt` as the terminal record.

Compute can restore the host manifest paths using the verified snapshots
below from its delivery report directory, then add all seven members in a
new commit and verify a clean archive. This is a byte recovery from the
completed attempt, with both preterminal and terminal states retained.

```bash
mkdir -p captures/logs
head -c 10866 captures/driver.log > captures/logs/driver.log
printf '%s\n' 'RUNNING 2026-12-08T05:36:37Z' > captures/status
sha256sum -c SHA256SUMS
(cd captures && sha256sum -c SHA256SUMS.host)
git add -f -- captures/captures-*/A5*/gpu-admissions.jsonl \
  captures/driver.log captures/logs/driver.log captures/status
```

The coordinator separately admitted three-arm development replay at
`b0bf6e26113930765ac4d14b93314a59171c4329` on independently accepted
`12789891`. This STOP still covers the archival capture. The additional
measurement uses its own recorded arm attempts and remains with Compute.
