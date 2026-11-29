# Runtime and scheduler replay independent review

29 November 2026 · Tier S · `local/20261129-07` · Fresh Codex reviewer `replay_review`

**ACCEPTED WITH MINORS.** Reviewed `f527715357717fa6f65ef57c894ebb39e82e560b` on
`137105071d8c8419cdd03f9ed78406a838d7ac8f`. The scoped P7 snapshot matches the
pre-decision card at `f2bde6cb`. Qualification requires admissible proof from the
same run for all eight settings. Scheduler recovery substantiates the acknowledged
ID, run key and attempt directory or records specific uncertainty about that ID.
Duplicate submission fails even after later recovery. All 20 initial expectations
and `git diff --check` passed.

Independent mutation checks rejected missing or wrong values for each P7 field,
a duplicate before, within or after recovery, and recovery with conflicting
attempt directories. A hold with the original ID and a specific identity mismatch
reason passed. The reviewer found that a measured fit STOP could be accepted with
an off-protocol server context. The correction checks exact server settings for
that receipt and adds a wrong-context fit STOP case. All 21 expectations passed
after the correction. The fixtures and checks do not connect to a host, open
a campaign artifact, or submit a job.
