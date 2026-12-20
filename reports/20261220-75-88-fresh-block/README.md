# compute/20261219-75 add. 88 item 3: fresh 4 + 40 qualification/rehearsal block frozen and scanned: PASS

- Task: `compute/20261219-75` (add. 88 item 3; Coordinator decision: a fresh block, no D.3 replay)
- Code scanned: research tip **`665487ba740b9b564d037ba18ef43ead9e15b451`** (`compute-20261219-75-b4f-launch-binding`). The scan read slot w, whose working files equal this tip. CPU only, Mac. It wrote nothing into the checkout: `-I -B`, and no new bytecode.
- No Ada contact, no remote job.

## Frozen block (rule fixed before the scan; one scan; no switch after any failure)

- **Starts:** 11,310,001–11,310,004 (4).
- **Audits:** 11,410,001–11,410,040 (40), ten per start in start order:
  - 11,310,001 → 11,410,001–010;
  - 11,310,002 → 11,410,011–020;
  - and so on.
- **Rule:** the production layout (`START_BASE` 11,300,001 / `AUDIT_BASE` 11,400,001), shifted +10,000. This puts the block above the frozen production blocks 11,300,001–11,300,364 and 11,400,001–11,403,640.
- **Block digest** (canonical JSON of starts, audits and pairing): **`7da157917c9c7d7b8899597176ad315215202c99e5a8f9611a8b08d25c0bcdfd`**. Bind this in 8h r3.

## Scan (`fresh44.py`, same checks as `scan44`)

| check | result |
|---|---|
| registry entries / bound | 110 / 110, inventory `930c4164…a414a1b` = bound |
| seed hits over all 110 registries (`a4_seed_roster._seed_hits`, incl. §4A, D.3, D.3c, C streams) | **0** |
| §4A forbidden blocks (`_a4_forbidden_blocks`) | 0 hits |
| D.3 instance seeds / D.3 audit seeds | 0 / 0 |
| overlap with production blocks | none |
| `b4f_roster.collision_check(starts, audits)` | **PASS** |
| **verdict** | **PASS** |

The block is new, so no outcome on it exists anywhere. The r5 rehearsal sentence now concerns this block. The fact that D.3 outcomes on the earlier candidate instances (6210/6211/6212/6214) were known stays in r5, as add. 88 item 4 requires.

**Prices, timing and r5:** the fresh instances change no price and no timing assumption in code. The sizing is timing-only, and the cost grid is not seed-dependent. Whether the qualification *measurements* on these instances differ can only be seen at qualification. A difference there gets reported, as add. 88 item 3 requires.

## Files

- `fresh44.py`: the scan script (`python3 -I -B fresh44.py RESEARCH_ROOT`).
- `fresh44.json`: the full output.

```
5aeede50f24366a2754cb834a7ae4ddd73814a0a9d0210cadf2e8ac9552602aa  fresh44.py
480978ac1d0abee6bd96a3e6937613566d943cdb1113dcc404fe8b0f2529a5cf  fresh44.json
```

## Next

1. Ada, after the health receipt: C12 and the containment proofs.
2. In-job dead-man wiring on the run path.
3. The paired endpoint fixtures.
4. The consolidation, with the block digest bound.
5. C4 detached on the final tip.
