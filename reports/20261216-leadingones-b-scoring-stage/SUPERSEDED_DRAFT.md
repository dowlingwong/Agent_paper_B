# Superseded draft (its prediction commit 218bf1daa held metadata only). See STAGE_RECORD.md

Needs, in this order: the author's approval of scoring, one Science ACCEPT on this exact text, a PLAN row. Fields in [ ] are open.

| Item | Pin |
|---|---|
| Prediction commit | `218bf1daaad0fb51d788d930e55b1c5b5d7558af` on main, descends from freeze source `1f905999d76082e8bb3665b0b5aabed4e1c0f066` |
| `screen.jsonl` | 5bf09989987052c7ae74354943d090cce645a067422fa387b814cf214f02fb27 |
| `prediction-receipt.json` | 6d9f4ac53711875dbb91908c4449c8f3c05911193cac8f514f27351aea89acef |
| `SHA256SUMS` | dc2cdfe7360f5119283ab7dbddb779ff635ce7480277bda85a31bc1b47f5fa1c |
| `attempt-01.terminal.json` | 64ae78779d8a0e9b16bc8edcd1d66a5b6ffb8ad51ba51a83363731c7b66f5b6d |
| Private `fits.jsonl` / `training.jsonl` | 9117750a849a40ed1614dd860e23338ef2db9f47c89206e94b86bab1e52141e8 / 72dcda5d6418d3ece134784f4a433f83aa151bf5d46e4af1986e0e6d9b2b1bbd |
| Scorer | `r1/c3/leadingones_b_scoring.py` 106ba9d43282aa8fca3b9ffbf82da17fdd599e92ad2b5580b6223e11a3d99879, commit [a descendant of the prediction commit] |
| Cells, tags, draws | 96 cells, 7 price tags with duplicates kept, 32 refits, 10,000 whole-refit resamples, 49,152 replay offers for path checks only |
| Allowance | one start, zero retries, one CPU lane, at most 30 CPU minutes and 2 GiB (synthetic timing at fit lengths on the Coordinator's Mac: 19.0 CPU s for 160 cells and 16 roots, 8.3 s for 4 roots, so about 5 CPU minutes for 96 cells and 512 roots; 188 MiB; not yet timed on deepthought2) |

**Staging.** The scorer reads all four files from one directory, but the terminal record lies one level above the sealed `attempt-01/`. Copy the four files byte for byte into a new private directory and verify their digests there. The sealed directory is not changed.

**Primary test** (unchanged from the pinned draft): at the exact mean price, on strict straddles, four configurations weighted equally, positive lower 95% endpoints for both the error reduction and the payoff gain. Two separate verdicts. An empty configuration makes the test unavailable. Adverse and inconclusive results are reported.

**STOP** on any digest difference, schema refusal, failed exact-law, payoff, masking or permutation check, replay path mismatch, or shortfall. Keep everything; no second start.

**Claim limit.** One-step screening in a known kernel at oracle-placed prices. No statement about terminal gain, transfer or Kev.
