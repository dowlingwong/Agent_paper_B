# Independent worker review of Paper C exact controls

**ACCEPTED for local/20261213-19 unit fixtures.** I reviewed
`ec4807d2b4722d6c192a63c9c3305486c754057d` against
`db57e6ef38d71f53bdc4d830a48f5b567f057308`, the Local card,
Writer's ORACLE.md at `5fc713fa` and the exact part of the design
review at `89124d6a`. Only two new standard-library modules and a
test module changed. The previous synthetic implementations are intact.

## Checks

I ran the following in a fresh checkout. All ten tests passed in 0.48 seconds.
The candidate diff passed `git diff --check`.

```bash
PYTHONPATH=paperC/src:. ../gate-prep-venv/bin/python -B -m pytest -q -p no:cacheprovider paperC/tests/test_oracle_exact.py
```

I independently used integers in units of 1/64 for each of the 204
verification states. With t = 4s and a private sign and integer u, the
favored branch advantage is 16 times the sign when the early signal is
positive for I, 16 on 4 ≤ u < 4+t for L, and 4t on u < 4 for X.
All other increments to this difference are zero. I checked the complete
signed payoff histogram, expected gain, q and regret of every state.
The exact directional sums, ties and cancellations agree with the frozen
table, including zero mean at 1/4 and 1/136 per channel overall.
The replay SHA-256 was
`4719a1a38cd37f9c7b3c685288f5b609d8ccda559a3e12f0a0a92b8e137d2e8a`.

For the four budget pairs in order I separately used prices in units
of 1/144 of 0, 0, 7 and 11. For price integer k the independent formula
was t(36−k)/1152 for L and max(0,9t−k)/288 for I and X.
All 48 results matched exactly as Fraction objects. The fixture tests
also exercise all twenty residual budget states, both fixed prices and
independent paired continuation tapes. The policy receives the public
projection before the key is generated. The input roster constructs
exact rational strengths. A future external parser should validate those
types and the finite domain before constructing states.

## Scope

This checks analytic identities only. No predictive fitting, seed study,
full trajectory run, remote work, data access or publication was performed.
The full matched suites are the worker's separate responsibility. The
design's launch review, approval and dispatch conditions remain in force.
