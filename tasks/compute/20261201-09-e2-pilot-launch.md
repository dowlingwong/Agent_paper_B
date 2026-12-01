# compute/20261201-09 — launch the Paper C digits E2 relevance pilot (signed) within Paper B priority

Signed and published at `main` `88ff2ec0`: `docs/r1/authorizations/paperc_digits_e2_pilot_20261201.md` (sha256 `59c25531…`), row R1-PAPERC-E2-PILOT-LAUNCH; code
`d7d1d021`, spec `4d484fc6…`. Follow the note and your binding receipt exactly: worker on deepthought2, proposer `gemma4_31b` (thinking off) on Ada card 2 via
route R1 (Mac two-hop, `caffeinate`, per-root forward check), fresh attempt id `<YYYYMMDD>T<HHMM>Z-a01`, the runner's `authorize` must pass against published
`main`; the ceiling (4,800 calls, 13,860 CPU executions) is enforced by the runner. **Paper B priority:** start only if deepthought2 and Ada card 2 are free of
Paper B need (G.5 addenda run on TASL; node 8 next; P.4 phase 2 later needs Ada cards) and do not take the TASL-7 proposer card. A lost forward is an
infrastructure re-attempt of the root. Report launch, progress, any STOP and the seal on `coord/compute`. The paired-fork component is not authorized.
