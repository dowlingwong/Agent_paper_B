# local/20261214-01 · Independent review of pre-assignment

**ACCEPTED to freeze this map for Compute’s read-only cross-check.**
The map SHA-256 is `45f42ce453f314f4996c256f5f0e2f8a3a79e4009ef1e669899cdcf453feafde`.

Reviewed fb521887e against dceffdd78 under coordinator card 19b2a185f.
Only ASSIGNMENT.md changed. The diff check passed. I worked in a separate
checkout with clean harness 9bb416805 and NumPy 2.4.4. I used independent
read-only Python checks on the existing private records. Neither original
script was executed.

- The canonical map digest, original STOP candidate, unchanged master,
  private master hash and 112 positional records all matched. Comparing
  canonical bytes after excluding the proposer stream, nonce and draw
  fields confirmed that all other fields stayed identical.
- The seven start hashes came from the pinned harness's editable files.
  I verified each of the 56 instances, task permutations, cell permutations,
  cap slots, audit draws and verification pairs against the PCG64 rule.
- In the traversal order at 4bc8c502d I independently derived every
  checked stream and its D26 values from the canonical SHA-256 inputs.
  Each smaller nonce failed disjointness at that point. Each recorded
  nonce was in range and the first to pass.
- Metadata matched 10cd31084. I converted 88 descriptors to 83 distinct
  closed intervals and included the runner's additional ranges, sweep
  and D.3 points, both pinned Paper C registries and their point claims.
  One master, 56 instances, 560 audits, 17,920 verification draws and
  26,880 proposer draws yielded 45,417 distinct integers. All cleared
  these exclusions.

This acceptance covers the private assignment only. Compute -13 still
checks the frozen bytes independently. Launch requires complete prior
D26, current Paper C and pending coverage against that same map. Stop
on a collision or missing input and never select further nonces. No
registration, software suite, protected read, device run or launch.
