# local/20261213-18 · Independent review of candidate exclusions

**ACCEPTED for the desk check and continued STOP only.** Reviewed
bbefb3c1ef8b1c57b58e2f4d81f722b398d07608 on bb5dcae4f. The only change
is CHECK.md, SHA-256 98728a0f3ba0b53bef5534441d49f1e9c7cf7c1889094683f65fe869ec12a8a3.

I independently hashed the P1 draft, runner, Compute checksum list, all four
listed artifacts and nine base sources. All matched. Using inclusive endpoints
I reproduced 88 records and 83 distinct intervals, checked both Paper C
registries, numeric v1 claims and all seven P1 ranges, and found zero overlaps
with each proposed range, 6901–6956 or either runner envelope.

The 4bc8c502d runner checks all numeric instance seeds together with the
master for uniqueness. Eight integers repeated across seven tasks yield
48 duplicate occurrences. The 560 audit and 17,920 verification slots
have the right counts but cannot receive draws from the current generator.
The verification maximum is 399,999,999 + 801 = 400,000,800.
The runner also needs collision checks for 26,880 proposer positions.

No assignment or launch follows. Require complete prior D26 and reservation
coverage, coordinator allocation and generator checks before map freeze.
No protected reads, generation or jobs. Documentation only, no suite rerun.
