# C15 `neg_inf` synthetic re-coverage — execution record

Task `compute/20261206-06` under `R1-G5-P11-C15-NEG-INF` (`main` `4921c787`). The exact
published SPEC block ran to completion on the worker Mac, local CPU only, with no production
seal or release storage mounted. No scheduler request and no remote session was used
(GPU-hours 0).

## Result (five lines)

- **PASS.** The exact SPEC block ran `rc=0` in 8 m 40 s (start `2026-12-06T12:39:04Z`, end
  `2026-12-06T12:47:44Z`), against clean `PUBLISHED` = `origin/main` =
  `4921c787093b15c7d71f7942d995aeb95ee0f083`.
- **Amended positive PASS.** The synthetic amendment `df62ce23…` produced 96 divergent
  proposals on the eight-node primary roster and 12 on the Forest Cover descriptive sibling;
  each stayed in its route with semantic negative infinity (`val_score` `-Infinity`), the
  eight-node primary build and both Student-t tail checks passed, and the train/dev release
  wrote `816` label rows (`train 544`, `dev 272`) with **zero** evaluation rows.
- **Refuse control PASS (as a control).** With the original readings on `refuse` and no
  overlay, assembly stopped on the divergent proposal: `generated_archive_opens: 70`,
  `outputs: 0`, `verdict: STOP`. No table, evidence or release output was created.
- **Prior cases carried forward PASS.** Both previously accepted synthetic positives were
  reproduced: eight-node primary roster, both Student-t bindings, Titanic MLGym included,
  three nodes excluded, test assembly and test release refused, `816` released rows and
  zero evaluation rows in each.
- **Raw-digest controls PASS.** The two canonical-digest failures on `mlab_cifar10` (main
  roster) and `mlgym_titanic` (addendum roster) each stopped before any seal open:
  `sealed_opens: 0`, `access_logs: 0`, `assembly_outputs: 0`.

## Pins and command

| Item | Value |
|---|---|
| `PUBLISHED` / `origin/main` | `4921c787093b15c7d71f7942d995aeb95ee0f083` |
| `FIX_BASE` (executable-diff base) | `7adb9b4b0a4178486dbe833ee7b817ee0d94aa54` |
| `ACCEPTED_TIP` (reviewed companions) | `16edac3650b379562ada02844f5d89e08bbe1a4f` |
| Candidate-code manifest | `9566935e9292775039216b9c9a22e98be446ee42402123342d3096f173bd5a34` |
| SPEC | `ecdbd94d6df69acbf9a165df432de48e3e0dbf9da62669140e867db0aabbd203` |
| Author decision (`authority.py`) | `70bc8238be3bad3075cf48ab7f35dd80c6d0726c40b24778899b54091f865da4` |
| Published `PLAN.md` | `55ab1d619e821372a89da3b8956286cb5b1c2e903c4ab8297e505af1a83c831c` |
| Interpreter | `.venv/bin/python` (Python 3.12.8) |
| Harness checkout | `/Users/wongdowling/Documents/autoresearch_harness` @ `897d83c8efa364ec2fdd37288241cc42e01d7274` |
| Checkout | clean linked worktree detached at `PUBLISHED`; `HEAD == origin/main`; empty `git status --porcelain --untracked-files=all`; all ancestry and package/original/candidate diffs empty |

The executed block is archived byte-for-byte as `run-synthetic.sh`. Generated fixtures stayed
in `/tmp/c15_neg_inf_4921c787/synthetic/` outside the record; only the SPEC's receipt and
metadata are committed here.

## Artifacts

| Artifact | SHA-256 |
|---|---|
| `synthetic.json` | `0f44f3da8ee3138ab4e6cd782aa9ea2870bf3ea548ff37d5018f87ee038cfb20` |
| `synthetic.stderr` (empty) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `package.sha256` (file) | `e0d0f29a6f995887cbcdf04c437793e7af50c5bfbd7a4c4b0d02c3e28f71c472` |
| `result.sha256` (file) | `c7f542fd03e4a173ab4050194feb64ca27d6ab8d1ab3a65f1dd116b6dc8f77e9` |
| `candidate-code.sha256` (file) | `9566935e9292775039216b9c9a22e98be446ee42402123342d3096f173bd5a34` |
| `author-decision.sha256` (file) | `6cbecb72897f9fbae22aa277683c4abdce4d136855e81795116a09c52054c2cd` (value line begins `70bc8238…`) |
| `run-synthetic.sh` | `9dc266a88f49935f78f5c1b83c36d59f88e05bacfd7e91c202c0aad446d8535a` |

`synthetic.json` has `neg_inf.verdict: PASS` (amended positive), two `prior_cases` (both
carried-forward positives), two `raw_digest_controls` (both STOP before any sealed open) and
`refuse_control` (`STOP`, `outputs: 0`). The invalid-readings and provenance cases are the
task-branch `r1/tests` cases named by the SPEC; no repository code changed here.

## Review and next

Independent tier-E coverage review of this record is required before the exact production
package review and any T1 train/dev rerun. This task did not authorise or start the rerun, and
no release attempt was made.

**Decided alone.** Ran the published SPEC block literally on a clean local checkout, local CPU
only; used the three published pins; kept generated scratch outside the record; started no
scheduler or remote job and opened no production seal or release storage.
