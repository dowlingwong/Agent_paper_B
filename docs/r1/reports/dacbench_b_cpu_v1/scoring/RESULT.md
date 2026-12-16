# LeadingOnes B · result of the one formal scoring (16 Dec 2026)

**Status:** published in full. **Science verdict, 16 Dec 2026: accepted, supported**, as an auxiliary consistency check ([verdict](https://github.com/dowlingwong/Agent_paper_B/blob/cff51624c163f2009eb54d79316f4b1c9b20807c/reports/20261216-leadingones-b-scoring-stage-v8/SCIENCE_RESULT_VERDICT.md)).

## Question

Does a forecast that sees the flip radius of the actual offer ("informed") beat one that sees only the state ("context") at one-step screening, when the radius is hidden information about a known kernel and the price is the exact mean gain of the state?

## Primary result

32 refits, 94 of 96 states (the two radii have different exact gains there), scores equal within a configuration, four configurations equal. 10,000 paired resamples of whole refits. Frozen before any validation number existed.

| Contrast | Mean | 95 % interval | Refits above 0 | Verdict (frozen rule) |
|---|---:|---|---:|---|
| Squared error, context − informed | 0.003133 | 0.003122 to 0.003144 | 32 of 32 | supported |
| Net payoff, informed − context | 0.016538 | 0.016300 to 0.016771 | 32 of 32 | supported |

Both lower endpoints are above 0, so the joint claim holds under the frozen rule. With exact conditional means as forecasts the payoff contrast would be 0.020944; the learned forecasts reach 79 % of it. They decide both radii of a state correctly in 64 % of state–refit pairs.

## What it does not say

- The price is placed by an oracle at the exact mean of the state. There the context forecast earns 0 by construction, whatever it does. The size of the payoff contrast belongs to this price.
- At the other six prices the informed forecast is also ahead on average, by 0.0003 to 0.0079 (`TABLES.md`, descriptive, no interval, no verdict); some differences of single configurations are negative.
- The interval covers training variation over 32 refits only. It is no interval over tasks, states or prices. Power was not known before.
- One step, known kernel. Nothing about terminal gain, trajectories, transfer, Kev or the gate.

## Checks

- One start, DONE, 216.4 CPU seconds of 1,800, 50,307,426 bytes of 1 GiB, no retry. One reading of the sealed result, recorded before the file was opened.
- `recompute.py.txt` recomputes both contrasts, all 32 refit values and both intervals from closed-form gain means and the published forecasts, without project code: exactly equal as fractions. The resampling indices are taken from the result file.
- Replay on 49,152 simulated offers: 0 path mismatches. It carries no evidence interval.
- No configuration is empty. All seven price tags are reported.

## Files

| File | Content |
|---|---|
| `scoring-result.json.gz` | complete scorer output; SHA-256 of the content `dc3d89c4eee95a196fcccbb65e6dfab3cb0422ff51c8724ae1283d213b16fe02`, of the gzip file `75f8a1f4ba1b65baa764724ce9bf93d390f14a7324c0fda4ac0c7ed16c79bcff` |
| `scorer-*.json`, `SHA256SUMS`, `attempt-01.terminal.json`, `start-01.json`, `custody.json`, `release.json` | intent, receipt, terminal records, seal, custody, release record, byte for byte |
| `TABLES.md`, `make_tables.py.txt` | every price tag and configuration: learned, exact, replay; all refit values |
| `recompute.py.txt` | independent recomputation |

Sealed and not published: `training.jsonl`, `fits.jsonl`, `scorer.log`. Authority: PLAN rows R1-B-LEADINGONES-RESULT and R1-BC-STAGE-SCOPE; stage record, operator and Science rulings in `reports/20261216-leadingones-b-scoring-stage-v8` on coord/coordinator.
