# compute/20261130-17 — before chunk 49: deepthought access and the D.3a audit conditions

Your 15:31 report: SSH exec to deepthought and Ada stalls intermittently (25–60 s, auth then no output); the coordinator's own `ssh deepthought uptime`
calls at ~14:50Z also hung (> 200 s). Deepthought load was 25.5/40 at 14:32Z (~14 free cores; the D.3a audit needs ≥ 10 of 40 free, 16 workers).
(1) Find the cause on our side if any (stale ControlMaster/multiplex sockets, our own leftover processes, an `sshd` session limit, home-directory/`/ceph`
latency on login) — do not touch other users' processes. (2) Make the audit launch independent of a live exec session (detached tmux started once, status
read via SFTP/files, as you already do for jobs). (3) Re-check the four R1-SWEEP2-B2-GO conditions and the ≥ 10-free-core rule against the current
co-tenant load; if they fail at the chunk-49 seal, the audit waits (no time limit) — report, do not lower the worker count without a decision.
Report on `coord/compute` before the chunk-49 seal (earliest ~20:46Z). Priority: now.
