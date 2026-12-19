# compute/20261219-76 — D.3c 144-campaign stage packet updated to 128 GPU-h cap and Linux attempt c PASS

- **Task ID / base.** `compute/20261219-76` (tier 2 preparation; addendum 7). Fetched
  `origin/coord/coordinator` `fbac1cb748d7d727a146e8a4db4faeb1687b584c`, `origin/main`
  `d4f06c705067cbaa4ac9065ef2af6444ad79fc75`, `origin/coord/compute`
  `00c39fa2d78d828b703790a453da0d0b57f838e7`. **Pause/holder checked first:** `PAUSED` absent;
  holder `76a2b79d-…` pane `%40` live; queue RUNNING. No launch, lease, campaign, GPU work or
  protected read; **-63 untouched and first**; old D.3c STOP and Linux attempts a/b preserved.

## Update (five lines)

- **Authority updated:** R1-BC-PARALLEL-DEC19 as corrected 19 Dec on research main
  `d4f06c705067cbaa4ac9065ef2af6444ad79fc75` (Codex `a3eec36b7`; `coord/infra` 4e87d725d; card
  addendum 7): D.3c cap **128 GPU-h** across TASL-7 and TASL-2 including engineering, search,
  distinct audits and failed attempts; **144 campaigns unchanged**; total additional allocation
  **394.25 GPU-h** plus 48 audit CPU-h; §4F and C unchanged; the provisional 80 GPU-h figure is
  recorded as superseded; **96-campaign suggestion not used**.
- **Budget reconciliation:** central both-held projection 77.68 + 33.864213 = **111.5442 GPU-h**
  leaves **16.4558 GPU-h** headroom under 128; stress **167.6042 GPU-h** can still exceed the cap,
  so the packet states elapsed-time checking at every complete unit and a stop-admission rule
  when the remaining balance cannot cover the next complete unit plus recovery, preserving
  incompleteness and reporting the gap. Historical smoke 13.564692 GPU-h remains separate.
- **Linux attempt c PASS retained:** `d3c-prod-r18-linux-receipts-20261219c` terminal
  2026-12-19T01:41:42Z, exit 0, DONE, TASL-7 CPUs 0–3, 0 GPU-h; matched-suite receipt
  `180e474c…`, zero new failure IDs after the documented race exclusion; old attempts a/b and
  old STOP preserved; Coordinator technical acceptance still required.
- **Packet republished** under `reports/20261219-76-d3c-stage-record/` on `coord/compute` with
  `pins.json` (authority/host metadata updated, 37 candidate file pins unchanged),
  `budget.json`, `D3C_STAGE_RECORD_20261219.md`, `packet_hashes.json` and regenerated
  `SHA256SUMS` (29/29 verify). New hashes: pins **`aeab15f9c9cab0eec34fe726ac206d8d10fb2f061d1896e01a48c99033c078c6`**;
  budget **`104f7e04ceb40a669b142de6f35caaa29409ef2e358e4ad1a7c53c18c0c00d35`**;
  stage record **`27eb9fd41e38cbae79ddaeec8859ad6cb3a3bb21edc8febf7656b38d5075cc42`**;
  `packet_hashes.json` **`dfa9164fdbd6780c59db954dcd4d57b3ed76bb2676d1e5d6883e3ef33b886278`**;
  `SHA256SUMS` **`ea50ca9afcaf14f648947f0154cd074681710e14b16b69591417c2925868223a`**;
  roster unchanged **`a0a1b50a19a662b616aa74863f79dccadb8f462e3000f56d119a2c63b4f67fda`**.
- **TASL-2 still offline; next clearing check recorded:** re-run SSH/TCP/Tailscale reachability
  from the Mac and TASL-7; if reachable verify host up, GPU, other users' jobs and disk before
  any lease; do not wait on TASL-2 for other work. Candidate `e5f6413b9` still needs
  Coordinator publication/merge and exact launch commit rebinding before any launch; Science
  ACCEPT + PLAN row still required. No -76 GPU work submitted.

## Delivery and limits

Report slot reused (detached, clean, `--check-reuse` passed at fetched `origin/coord/compute` tip
`00c39fa2d`); no new worktree, zero new local branches. Inherited worker-home local name
`compute-20261209-round155` = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (dependencies:
live `-63` and pre-existing staged/WIP state). Next: Coordinator submits the republished packet to
Science; no launch from Compute before Science ACCEPT + PLAN and a Coordinator launch binding.
