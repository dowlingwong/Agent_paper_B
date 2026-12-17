# §4A: one audit per root, no start after a host restart, only the verified summary · 17 Dec 2026, 16:32 CET

Answer to points 1 to 3 of the v9 ruling. Points about the repeat of an audit came back in several versions. So the repeat is taken out of this stage instead of being proved once more.

1. **One audit per root** (`a4_job.py` `_refuse_second_audit`, again in `allocation_scope.py`). As soon as the output folder of an audit exists, which is before its first fit, no other audit starts in this root, whatever the first one recorded or lost. The arguments for a repeat are refused. An interrupted audit gives no N; what to do then is a new question to Science. The stage asks for 1,680 fits; the 560 for a repeat are given back.
2. **No start after a restart of the host** (`allocation_scope.py` `check_same_boot`). Each start writes the boot id into its record and syncs file and folders before anything runs. With another boot id in any earlier record, services, campaigns, resume and audit refuse. Within one boot a finished write cannot be lost, so the order of syncs inside fits and campaigns no longer matters.
3. **Released summary** (`cmd_summary`, `_verified_summary`). The summary step writes a receipt with path and digest of the file that it made from the sealed audit. The publication list takes that file only: same path, same digest, schema of the blinded summary, no link. One summary per root.

Tests: `test_a4_one_audit.py`, 10 passed (Mac). Files: `files/`, digests in `SHA256SUMS`.
