# Independent tier-E review of the T1 G.5 campaign-divergent reading amendment

**ACCEPTED at `7276496e7946a1b79e761a229dd89d68d7e49021`** against published base `8bc3669aba31fb49133d0a1e05359238e3b014c2` for `local/20261206-03`. I did not write the candidate implementation. This verdict covers the proposed executable and author package. The coordinator's full-suite comparison, author signature, independent coverage review of the formal C15 execution and exact production package review precede any production rerun.

## Findings and closure

- **B1 closed.** At `90de4f8e`, P.4 phase 2 passed wire-format rows from `sft_data.load_table` directly to `serialize_t1.table_prompts`. The prompt validator requires numerical NaN for the feature fields that are unavailable on T1, and those rows carried JSON null. Commit `0d9d07c6` restores the numerical values through `dataset.decode_g5_proposal` after table and receipt checks. The regression renders a later P.4 prompt and checks its divergent history and feature hash. The existing generic SFT loader and feature hash retain their bytes. The other generic SFT table callers use exam membership fields or T0 sweep replay.
- **B2 closed.** At `0d9d07c6`, the metadata-only C15 authority check accepted a published author table containing a malformed T1 test-release cell. `test_released` returned false for that cell. Commit `7276496e` stops on the presence of that row ID in the published author table, before release-row and amendment validation. I reproduced both the earlier acceptance and the corrected refusal in private Git clones.
- The amendment binds the exact published author cell and file digest to a valid original note, run ID and spec digest. Assembly and integrity bind the same provenance before replay. The `refuse` control retains the original behavior. The amended table encodes negative infinity as a JSON string and numeric missing features as null. The reader restores the operands used by A0, A2, oracle and SFT. The audit labels remain independently derived and joined by proposal ID. The C15 plan carries forward the accepted metadata checks, uses generated seals for the new positive and refusal cases, and checks primary versus descriptive routing.

## Independent checks

- On the accepted tip, 13 focused tests passed under Python 3.11.5 with harness `897d83c8efa364ec2fdd37288241cc42e01d7274`, including both legacy signed-note cases, amendment refusal, strict-JSON assembly and integrity replay, P.4 prompt rendering, and rule and oracle rewards. Command `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_t1_g5_seal.py -k 'readings or leave_out or amendment'`.
- The exact draft with its two proposed signature substitutions and published-plan cells generated from the delivery text passed the unmodified `authority.py` in a private Git simulation. The route decision alone, an unsigned amendment with the correct digest, a wrong digest, duplicate S8 and C15 cells, and a present malformed T1 test-release cell all refused. The simulation used only repository metadata and did not publish or open protected data.
- `git diff --check` passed and all nine candidate-code entries verified. The published PLAN, original authorization files, G.5 spec, signed T1 package, prior C15 packages, signed SFT module, feature hash, and release modules compared byte-identically against base.

| Binding | SHA-256 |
| --- | --- |
| C15 spec | `c53fa503ccc31b0251d2ec8d925bc43bd10a1d4728e75a3683868ef7ff814c33` |
| Release delta | `6b469217d9c6d217ee31b298a020e2365bbb39325dbf72e1304f6c06a2a98ef8` |
| Candidate-code manifest | `fd3fe82c5e85e88a96e067f9b8b2be8d6277b527831539c083d8c6714a503243` |
| Unsigned amendment draft | `68836e4a1c2b536cf7f326851e77a9b568e315628dabeff60c20a6132d2204a2` |
| Amendment bytes with the two simulated substitutions | `74bd96b53372457859eeb59ccb8299165cfea353a9a9851902ad406e43c40e36` |
