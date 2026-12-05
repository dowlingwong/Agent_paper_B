# Independent Tier-E review re-check — Paper C digits E2 paired-fork preparation

Claude Code re-checked the supplied note-only diff and operator fixture transcript after the [round 1 repository review](PAPERC_DIGITS_E2_FORK_BINDING_REVIEW_20261205_R1.md). References below to the launch row describe the draft instructions for a future signed row.

Verdict: ACCEPTED
Code-Commit: d5892031942b29b5b36e84011f6f3b2b29152466
Spec-SHA256: ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026
Reviewed-Candidate: 730877b53800e37632556f47e358b8a50b8102e0

**Basis:** This verdict rests on the supplied diff. My local git, spec-hash and seed-formula commands returned no output I could use, so I did not independently confirm three things:
- that 730877b53 touches only this one file;
- that `paperC/` is unchanged since d58920319;
- that the spec hashes to ec2fb159….

The coordinator suite gate should confirm these.

- **Recommendation 1 (seed distinction): addressed.** The diff states that suffix candidates use the replicate training seed. It states that the inherited incumbent and captured candidate were trained at the reference root seed. It also says N0 compares them on the same reference split.
- **Recommendation 2 (reservation in launch row): addressed.** The launch row now records these inclusive ranges and labels:
  - reference roots 54072–54095 (24)
  - training seeds 56000–56047 (48 = 24×2)
  - joint audit seeds 10560000–10560479 (480 = 24×2×10)
  - design keys 60112/60113, keeping their reserved roles
  - D.26 labels 120226/120227

  The counts match two replicates and ten validation seeds per replicate.
- **Unchanged:** Approval authority (coordinator fills only `approved` and `signed_by`) and the digest binding are the same. Manager-Bound 9600, CPU-Bound 4344, `Dispatch: false` and the Attempt-ID are the same. The diff contains no code or cap edits.
- **Transcript:** The 7/7 pytest pass is the operator's run, not mine.
- **Still required:** the separate coordinator suite gate, an independently accepted inert Compute receipt, and the author signature.
## Round 2 independent Tier-E delta recheck (6 Dec 2026)

Verdict: ACCEPTED
Code-Commit: d5892031942b29b5b36e84011f6f3b2b29152466
Spec-SHA256: ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026
Reviewed-Candidate: 5e3ca2476d6090016f336a82bdacf4b499ddb5ee

- I compared the candidate with merge parent `0fa8d77613126e9266c4042a2bdfea9715ed5ca3` and prior delivery `68ee5a01288921205364da9d1a744ac1658d18a8`. The round 2 fork delta is confined to the test's NumPy monkeypatch. I reproduced the original cohort test failure in a fresh directory using the parent fixture and NumPy 1.24.3. Replacing `DRAW_NUMPY` rewrites only the regenerated manifest's `draw_numpy` field and raises `ValueError: the checked expansion differs from the frozen seed manifest`. The fixed test simulates the pinned NumPy runtime while retaining the manifest's version field and reaches the forced partial STOP and seal assertions.
- I regenerated from the registry blobs at published base `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b` and independently ran `load_manifest()`. Both reproduced the frozen manifest byte for byte, SHA-256 `055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d`. I independently expanded 17,280 unique D.26 proposer keys against the registered numeric blocks and 340 prior campaign streams (a03, A/A, D.3 including smoke, and guarded-first), checked the 554 distinct numeric values, and observed the Q1 collision fixture reject the overlapping worker block.
- I verified all 23 spec pins directly against the executable, prior delivery and candidate Git blobs. The draft's bytes match the prior delivery (SHA-256 `47f44721f239ef10e5f47f4714537bdecfef0abf0ab9ff7ba7df7c6449809b88`), with `approved: false` and `signed_by: pending`. The spec bytes and hash match the prior delivery and the draft.
- I ran all seven tests in `paperC/tests/test_e2_fork.py` serially against the clean exact harness `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`. Python 3.11.5 / NumPy 1.24.3: `7 passed in 8.33s`. Python 3.12.8 / pinned NumPy 2.4.4: `7 passed in 3.30s`. `test_real_harness_arms_revision_and_manager_cap` ran and passed both times. These results satisfy the focused-test and manifest portions of condition C. This verdict covers preparation. The coordinator's broader suite gate and signed launch requirements remain separate.
