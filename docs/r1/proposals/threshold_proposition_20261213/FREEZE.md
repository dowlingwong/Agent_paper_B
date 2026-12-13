# Threshold loss on synthetic edits • pre-run specification • 13 December 2026

Writer/20261213-15, runbook §4C.1–2. Research base 99abe5f2c309c5a2f41f7604e8aff69c9e60ed0a,
manuscript main 31a0483b0d455125d9d62ebbebf0e57942f878bd. Mac CPU, double precision,
fabricated inputs only. Commit this file before the first new numerical experiment.
This engineering check changes no proof status, policy or evidence authorization.

## Population and estimand

Every opportunity executes once. An inert edit has increment D and observation H both zero
with probability p. Otherwise D = mu + tau Z, H = D + sigma E for independent standard
normals Z and E. Compare payoff D times the difference in keep indicators (oracle minus
constant) on the same draw. Keep iff H strictly exceeds the cutoff. Compare exact expected
loss L, paired simulated mean and U = w(t-c)^2 for t = -mu sigma²/tau²,
s² = tau² + sigma² and w = (1-p) tau²/(2 sqrt(2 pi) s³). Here pi is the circle constant.

Use the Cartesian product in this order, last index fastest. All numbers are in one gain unit.

- sigma in {0.5, 1, 2}, p in {0, 0.75}, tau in {0.5, 1}
- dispersion d in {0, 1}, constant c in {-1, 0, 1}
- two equally likely edit types t in {-d, +d} in that order, even at zero. Set
  mu = -t tau²/sigma² so changing the noise or signal scale preserves the threshold pair.
  Thus the weighted mean is zero, the weighted variance is d² and the signed offset is c.

Append these single types in order (mu, tau, sigma, p, c).

1. No noise (1, 1, 0, 0.25, 1).
2. Tiny positive signal variance (-1e-8, 1e-4, 1, 0.25, 0).
3. Right tail (0, 1, 1, 0, 12) and left tail (0, 1, 1, 0, -12).
4. All inert (1, 1, 1, 1, 1), a zero-weight extension.
5. Manuscript illustration (1, 1, 1, 0, 1).

Also pool the first two single types, right tail and all-inert type with probabilities
0.1, 0.2, 0.3, 0.4 at common c = 1 for an analytic unequal-weight decomposition.
Check strict ties at the oracle and static cutoffs and zero no-op payoff even when actions
differ. Require rejection of tau = 0 by the threshold implementation.

## Acceptance fixed in advance

1. Integrate the absolute posterior mean times the non-inert H density over the disagreement
   interval using scipy.integrate.quad (absolute and relative requests 1e-13), multiplying
   by 1-p. Cross-check the signed difference in Gaussian values, r1.c3.rules gap_exact,
   threshold and gap_bounds, including the endpoint lower bound. Require finite values,
   quadrature error estimates at most 1e-10, and absolute discrepancies or inequality
   violations at most 1e-11 + 1e-11 times the larger absolute operand. Require exact zero
   L, U and simulated difference for identical rules and the all-inert case. At c=t check
   the zero gap for every type. Both tails must have U > 10 L > 0.
2. For each pair and the unequal pool compare direct mean U with mean weight times
   (weighted population variance + squared displacement of the weighted mean from c).
   Apply the same tolerance. When mean weight is zero return zero without normalization.
3. Draw 500,000 independent trials per type using NumPy PCG64 seeded by [20261213, i],
   zero-based type index i in the order above. Draw inert uniforms, Z and E in that order.
   Use actual signed payoffs, never absolute simulated gains. Use the theoretical standard
   error from the second moment integrated on the same interval (add posterior variance
   tau² sigma²/s² to the squared conditional mean), subtract L² and divide by n before
   taking the square root. Require |mean - L| <= 6 SE + 1e-11 for every type. Also record
   empirical SE, switch count and effective nonzero payoff count. A noisy negative mean
   or mean above U inside tolerance is sampling error. This is a fixed engineering screen,
   not an exact simultaneous confidence statement. Flag sparse or low-resolution estimates.
4. **Misspecification stress, outside the proposition.** Last stream, same n, p=0,
   mu=tau=sigma=1, but H = D + E + 2. Compare the nominal cutoff -1 with c=1.
   Predict negative nominal-minus-static payoff because 1 is the shifted oracle.
   Integrate using the true shifted observation law and signed action difference. Apply
   the same error tests against that expectation and require the simulated sign to be
   negative. Show the naive proxy separately. Exclude this row from theorem checks.

Preserve all rows and failures. No seed search, extra draws, tolerance changes or selective
omissions. Investigate discrepancies before accepting. Real data and prospective work are
design only. No access to test, gate or C1 material, no launch and no proof promotion.
