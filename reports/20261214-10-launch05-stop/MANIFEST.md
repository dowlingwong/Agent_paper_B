# Evidence manifest — `compute/20261213-10` launch-05 STOP

Copied byte-for-byte from the hosts on 2026-12-14 after the run was terminal and both leases were
released. The host attempt root is sealed; its `launch-05/SHA256SUMS` verifies rc 0 over 2540
entries (`sha256sum -c SHA256SUMS --quiet`).

| Local file | Host source |
|---|---|
| `STOP.json` | `tasl2:/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-05/STOP.json` |
| `CAMPAIGN-STOP.json` | `…/launch-05/CAMPAIGN-STOP.json` |
| `launch-05.SHA256SUMS` | `…/launch-05/SHA256SUMS` |
| `launch-05.driver.log` | `…/launch-05.driver.log` |
| `sidecar.log` | `…/launch-05/sidecar.log` |
| `GPU_H_6_2_CROSSED` | `…/GPU_H_6_2_CROSSED` |
| `gpu_h_watch.log` | `…/gpu_h_watch.log` (snapshot 2026-12-14T10:28:09Z) |
| `proposer/gpu-lease.json` | `tasl7:/home/dowling/r1_tracks/d3c_proposer_20261214c/proposer/gpu-lease.json` |
| `proposer/proposer-attestation.json` | `…/proposer/proposer-attestation.json` |
| `proposer/driver.log` | `…/proposer/driver.log` |
| `proposer/run-record.txt` | `…/proposer/run-record.txt` |

`SHA256SUMS.local` hashes these local copies (`sha256sum -c SHA256SUMS.local` from this directory).
The `gpu_h_watch.log` copy was taken one minute after the remote hash quoted in the STOP report, so
its local hash is the one in `SHA256SUMS.local`.
