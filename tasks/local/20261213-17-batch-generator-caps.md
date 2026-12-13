# local/20261213-17 — batch integration: generator caps I2 (Local half; after -16)

Tier-E 4650d4dcc §8, I2: the manifest generator's CPU cap comes only from optional metadata and defaults to 0, ignoring the Local
`cpu_seconds` budget (interop.py:199); the device-hour cap comes from `device_seconds` (interop.py:205-210) while consumption defaults to
GPU+CPU hours (monitor.py:1089, :1100) — with defaults all three of the reviewer's scenarios stalled. Make caps and consumption use the same
units and the same source (Local manifest budgets), with tests using the generator's DEFAULTS and non-zero charges. Coordinate with Compute
(compute/20261213-16). Matched suite, worker review, report.
