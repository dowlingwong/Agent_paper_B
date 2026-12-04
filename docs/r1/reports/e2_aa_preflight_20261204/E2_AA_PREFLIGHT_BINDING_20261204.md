# Paper C digits E2 A/A inert preflight binding

Code-Commit: 075af61f0e2732e4773144df5d065dcfc0a4177f
Spec-SHA256: b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687
Verdict: ACCEPTED
Attempt-ID: 20261204T0000Z-aa01

Compute card `compute/20261204-02` ran the bound inert preflight on
deepthought2 in attempt-2 `20261204T0000Z-aa01` and it returned
`dispatch: false`, exit `0`, with one ready admission receipt read.
The empty L40S card 0 (`GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa`) was
held under our own `gpu0.lock` lease; the pinned Gemma 4 31B Q4 GGUF and
llama-server served the declared loopback endpoint; the reviewed watcher
published `route_state: ready` and `paper_b_clear: true`. The preflight,
server and watcher ran under affinity `0-62`, and the card, port and lease
were released. No A/A output, scratch or sealed root exists.

| Evidence | SHA-256 |
| --- | --- |
| [Compute record](RECORD.md) | `99ed338ca65e08615eb1e9b727ec733c1202fe7c625f2f3eee5fb536b71f7512` |
| [Attempt-2 manifest](attempt-2/SHA256SUMS) (32 files) | `c67ee8bdb2aeeb9badab17f5e56363fc674ead0fd995ecf1ec2f464e00a50300` |
| [Attempt-2 result](attempt-2/captures/RESULT.json) | `06ca5033eb042f2a8ce4220f0207167f2cef9739b16e14f95f845ee82c1bdcf6` |
| [Ready admission](attempt-2/captures/admission_ready.json) | `ee6a09beed92346808e01f93566e8708be191bfec0da5ebb47a3ece337fa9a13` |
| [Preflight stdout](attempt-2/captures/preflight.out) | `5a244fe6cf7a03cd31bff39f355794939a4866358eb4937065c28b2ed24123cc` |
| [Bound identity](attempt-2/receipts/identity.json) | `1da2b11e507104e9d449778d355470a1fda706ff3fd42ee146f604e9a3443c30` |
| [Watcher affinity](attempt-2/captures/watcher_affinity.txt) | `2ec092b8bb47606e080617eef8f61aa1f8dbfeec00400a6983ef3157215d6c18` |
| [Exact external spec bytes](aa_spec_7840e31c.json) | `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |

An independent tier-E review of the record and captures is requested from the
coordinator. This binding does not authorise a signed launch or collection.
