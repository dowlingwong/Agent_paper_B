# compute/20261205-02 — Paper C A/A restore launch (after compute/20261205-01 is delivered; Paper B first)

R1-PAPERC-AA-RESTORE-LAUNCH (`main` `96c50f3c`; author signed 5 Dec). Signed note `docs/r1/authorizations/paperc_digits_e2_aa_restore_20261204.md`
sha256 `73cb4434…f2`; coordinator check: unmodified `e2_aa_run.authorize()` on published main returns that digest.

Launch attempt `20261204T0000Z-aa01` exactly as the note's "Publication and dispatch" section says: clean detached checkout at `075af61f`, spec bytes
by path, fresh production admission on deepthought2 (keep server, watcher and lease alive across both commands, per the note review). Hard ceiling
1,920 calls / 492 CPU. Yield to any Paper B work (the T1 release goes first on shared resources). Report launch, progress and the sealed result;
STOP and report on any refusal, DEFER or FIDELITY_STOP.
