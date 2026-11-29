# compute/20261129-11 — P.4 qwen retries under a coordinator main-freeze

The two qwen arms STOPped in `trackp.py sft-data` because the coordinator merged to `main` during their staging window (E-INT receipt 06:19, smoke note
06:55). That is the coordinator's process error. **Main freeze:** from `main` `30c09003` the coordinator makes no merge to `main` until you report that each
retried qwen arm has passed `sft-data` (or stopped). Do: when Ada answers, finish the `qwen3.5-0.8b-base` output transfer and seal it as `attempt-1`
(protocol STOP), then resubmit `qwen3.5-0.8b-base` and `qwen3.5-4b-base` as new attempts from the published note (one empty leased card each; card 7 is
free, card 4 if free), fetching `origin/main` at `30c09003`. As soon as both have passed `sft-data`, push a one-line report "P.4 qwen past sft-data" so the
coordinator lifts the freeze. `kev-4b` keeps running. If Ada stays down, record the outage times; the freeze stays until the retries pass.
