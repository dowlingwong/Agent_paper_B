# Attempt a — setup refusal (not a diagnostic result)

`tmux:theory-diagnostics-20261211a`, pane `%0`, PID 1210528, started `2026-12-11T03:04:11Z`, ended
`03:04:21Z` RC 2. The code checkout at `/work/dwong/theory_diagnostics_20261210/paper` was a **shallow
clone** of `e35fbd69b9e88d9c2180c91e603d0c9a39e3e14c` (`git rev-parse --is-shallow-repository` = `true`).
Its object database did not contain the release-code commits checked by `r1/c3/release.py`.

The preflight passed and is label-free (144/144 readable train/dev roots per sweep, 0 label reads; hashes
identical to attempt b). The run then stopped in the first receipted label read:

```text
r1.c3.release.ReleaseStop: STOP: R1-S2-LABELS-TRAINDEV-RELEASE's release-code commit is not a published
ancestor with r1/c3/release.py
```

and for sweep 2:

```text
RuntimeError: STOP: committed PLAN or regular gate code unavailable
```

No diagnostic was computed; no test/evaluation value, sealed path, credential or GPU was touched. The
files here preserve the setup refusal for audit. They are **not** the run result and must not be read as a
blocked scientific outcome. Attempt b is the result; its `run/` and `preflight/` are the parent directory.

**Repair applied before attempt b:** `git fetch --unshallow origin` and
`git fetch origin '+refs/heads/*:refs/remotes/origin/*'`; then
`git merge-base --is-ancestor a9d8ff5e6964ae25730b266d854927d85dc99c94 origin/main` passed. The working
tree remained at `e35fbd69…` and clean.
