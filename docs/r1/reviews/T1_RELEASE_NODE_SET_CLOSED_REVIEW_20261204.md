# Tier-E review: Paper B `local/20261204-01`, closed eight-node T1 train/dev package

**Verdict: ACCEPTED WITH MINORS**, with one required fix before the amendment is frozen and one scope gap to fill in the signing batch. The verdict covers only the four proposal documents as unsigned, label-free candidates, read in the worktree that the session status reports as `e77ec2f4` with no local changes. It does not authorize a signature, assembly or release.

**Limit on this review:** I had no shell and no read access to the git metadata directory. So I could not:
- run `git diff 055d2601..e77ec2f4`, or confirm that the commit changes only these files;
- check that the files I read match `e77ec2f4` byte for byte;
- recompute any SHA-256.

I checked digests by matching them against published records, `SHA256SUMS` files and code constants. A reviewer with git access must still run the exact-commit diff and recompute the hashes.

No protected payloads or credentials were opened.

## What was checked

**STOPs (four, all correct).** The STOPs match the signed rows R1-G5-NODE8-EXCLUDED, R1-G5-METAMAZE-EXCLUDED, R1-G5-FORESTCOVER-EXCLUDED and the ETTh1 G5-DIV A node STOP.
- **Node 8:** STOP 3 (9/80) and STOP 9 (6 groups, projecting 18). The exposure of the label seed 7001 value is disclosed.
- **MetaMaze and Forest Cover:** wave-1 timing STOPs with no audits. Forest Cover is recorded with no 1GC descriptive value, as the row requires.
- **ETTh1:** STOP from the sealed wave-2 checks (39/132 above 0.2).
- Each document says these nodes get no rerun, no wave 2 and no re-basing, and contribute zero labels or soft targets.
- The four addenda digests I spot-checked all appear in the in-repo seal and run-final records. These were the node, attempt, run-final and wave-2 check receipts, plus Titanic's node and run receipts.

**Closed roster (correct).** The roster is the seven main nodes plus `mlgym_titanic`, as R1-G5-FORESTCOVER-EXCLUDED (2) states.
- The preflight builds its expected set as `T1_NODES_V1 − {AR}` plus Titanic. In code, `p3_split.py:69` and `g5_tasl.py:159` give exactly those eight nodes.
- The `assemble` command passes only the Titanic addendum spec.
- Tail laws: ν = 5 applies only to ogbn_arxiv and breakout_minatar, so the other six primary nodes are Gaussian, and so are the other five supplied main nodes. This agrees with R1-G5-TAILS, R1-G5-TAILS-EXPANSION and R1-G5-TAILS-CONSUMERS (scale `s·√((ν−2)/ν)`).

**Decision cells (correct, and they fail safely).** The checklist and the procedure contain the same cell.
- It matches `release.row_text` / `row_pattern` (`release.py:129-166`): the same `WHAT["T1"]`, prerequisite and amendment paths, and nodes in sorted order.
- Seven nodes bind summary `945abc0a…` and Titanic binds `67355b66…`. Both digests are corroborated in the REL-T1-G1B copy records and reviews.
- The split hash `4dd46796…` matches the C15 `METADATA_SHA256SUMS`.
- The release commit `8af98215` is the same as the amendment's implementation commit.
- The placeholder `<FROZEN_TAIL_AMENDMENT_SHA256>` does not match `_HEX`, so `release_row` would STOP if the cell were published as is.

**Amendment key block (correct).** It has 13 keys, which equals the required set in `release.py:343-344`. `frozen: false` and the `PENDING` signature fields will correctly fail the resolver until the amendment is frozen. The fenced block is at the end of the file, as `_final_block` requires.

**C15 still pending (handled correctly).**
- The checklist names five hashes under "pending coverage acceptance" and requires a separate tier-E coverage acceptance before the signing batch.
- The reviewed SPEC hash `b18c552b…` matches the hash in R1-G5-P11-C15-REHEARSAL.
- No document treats the Compute PASS as acceptance. This agrees with the row ("Review and record the coverage separately before its first use").

**Sealed-reader signing boundary (described accurately, and correctly held).**
- The description matches `g5_seal.reduce_rows` (`g5_seal.py:538-566`) as called from `SealedTree._open`. At train/dev the reader parses the evaluation-seed rows, checks that every `ok` value is a finite number, drops them, and returns only the drop count.
- The draft notes the possible conflict with the signed note's `t1_table_readings` ("every evaluation value stay locked until R1-T1-LABELS-TEST-RELEASE"). It separates the C15 containment evidence from authority to validate production rows, and it holds production assembly if the authority is unresolved. That is the right stance.

## Findings

**m1 (fix before freezing the amendment): the exclusions table is broken.** In `G5_TAILS_PREREG_AMENDMENT_DRAFT_20261130.md:39` a blank line splits the "Recorded exclusions" table. As a result the `gc7rc_forestcover` row (line 40) shows as plain text outside the table. These bytes become the frozen amendment that the author signs and the digest binds, so remove the blank line before computing the final digest.

**m2 (fill in the signing batch): the reader's validation scope is understated.** The boundary text mentions the schema and plan checks and the finiteness checks. It leaves out three other ways evaluation rows can affect the outcome at train/dev:
- `J.read_rows` checks every row, including evaluation rows, for schema, plan, seeds, isolation, code state and one row per planned run.
- An `infrastructure_failure` row of any seed causes a STOP (`:555-556`).
- A non-finite evaluation `ok` value causes a STOP.

So a STOP can reveal one bit about evaluation content, and `evaluation_rows_dropped` is returned. If the coordinator asks the author for this authority, the internal-validation wording should list these items.

**m3 (advisory): three digests rely on an external report.** These are the main-run digests: node 8's `wave_checks_wave1.json` `7cbaa1d5…`, node 8's receipt `f76ca627…` and the main run seal `198330e5…`. Their only sources are the external Compute report at `8cc69eab` and the reviewed C15 `roster.py`. The in-repo ledger `g5_t1_release_inputs_20261202/RECORD.md` contains only the seven sealed nodes. Confirm these three against Compute's report in the exact-package review.

**n1 (nit): two commits cited for the C15 PASS.**
- The procedure, step 3, says Compute reported PASS "at `42d8a93e`".
- The checklist cites the Compute report tip `758518b8`.

Say which is the execution commit and which is the report commit, so the signing batch binds the right one.

**n2 (nit): stale header.** The header of `POST_G5_READINESS_20261130.md` still credits only the `local/20261203-02` update. Its T1 row now reflects the Forest Cover exclusion, so add `local/20261204-01`.

## Scoped verdict

**ACCEPTED WITH MINORS** for the label-free content of the closed eight-node T1 train/dev package: the STOP dispositions, the roster, the unsigned decision-cell template, the amendment draft and key set, and the procedure.

Conditions before signing:
1. Fix m1 before the amendment digest is computed.
2. Cover m2 in the scope given to the author.
3. Have a reviewer with git access run the exact `055d2601..e77ec2f4` diff and recompute the SHA-256s.

This acceptance does **not** cover C15 coverage acceptance (still pending), the frozen amendment bytes, author signatures, or the authority for in-reader validation of evaluation rows. Production assembly and release stay held until each of those is settled.

## Independent recheck with Git access

# Tier-E recheck: `ea47ef190704ea62dec2a3c05be2b7d0a50a7bd1` against `055d2601e0945ed3bc337d32212c4d6821045825`

**Verdict: ACCEPTED WITH MINORS (scoped).** The diff and hash reproduction succeed. The corrections from the first review are present, and the closed eight-node roster is consistent across all four files and with the 4 Dec author rows. This acceptance covers only the proposal bytes. It does not approve the release, the C15 coverage review or any author action.

## What I actually ran

All of these were read-only and run in the `t1` worktree:

| Check | Result |
|---|---|
| `git rev-parse HEAD 055d2601 ea47ef19…` | HEAD = `ea47ef190704ea62dec2a3c05be2b7d0a50a7bd1`; base resolves to `055d2601e0945ed3bc337d32212c4d6821045825` |
| `git status --short` | Clean |
| Commit chain (`git show --format=%H%n%P`) | Straight line: `055d2601` → `e77ec2f4` → `cb8ddc42` → `ea47ef19` |
| `git diff --check 055d2601 ea47ef19` | **No output, no whitespace errors** |
| `git diff --name-status` | 4 files, all `M` (listed below) |
| `git diff --stat` | 129 insertions(+), 83 deletions(-) |
| `shasum -a 256` (working tree = HEAD, tree clean) | See below |

```
8264a410adaea8f2437e560d7ecbecfc97d7fb7697515a84d3a71adc9def3e7c  docs/r1/proposals/G5_TAILS_PREREG_AMENDMENT_DRAFT_20261130.md
1781e43af1281b30dab4bbe2d46afcd028b4cda2f05e73dba6c5f1d6f5a02af6  docs/r1/proposals/POST_G5_READINESS_20261130.md
eb2cf0f1be1e026def7824a10471c617dd09fcff235448acff21fb48184875d2  docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md
8148be16c3a9487df685c3c21de09dd3258cb61f1428219ce4c4c759a75b34ae  docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
```

Other checks I ran:
- **Pinned input hashes, recomputed locally:** seven-node G.1b summary `945abc0a…7e67`, expansion summary `67355b66…aa10`, S13 audit `40555623…a4a3` and preregistration `aa1a961b…7cc5`. All match the cited values.
- **Forest Cover and run-final digests (grep across `docs/r1/reports`):**
  - Forest Cover attempt `0a37a110…` and node `2d38e782…` appear in the addendum-4 STOP record and in the seal JSONs.
  - All four run-final receipts (`0608e896…`, `795494f3…`, `9c351821…`, `bf828e0c…`) appear in `g5_addenda_run_final_20261203/RECORD.md` and in the matching `run_final_*` and `verify_*` JSONs.
- **Linked files:** every relative link the diff adds or relies on exists, including addendum 4 RECORD, run-final RECORD and the Titanic addendum spec.
- **Decision cell:** the cells in the bindings file and the checklist are byte-identical. They list exactly 8 nodes, with no `gc7rc_forestcover`, and `<FROZEN_TAIL_AMENDMENT_SHA256>` is still the only placeholder.
- **Author rows:** checked against PLAN §10 rows R1-G5-FORESTCOVER-EXCLUDED and R1-G5-P11-C15-REHEARSAL. The roster wording, "no descriptive 1GC value", spec SHA `b18c552b…` and the C15 limits all match.
- **Code check:** I compared the "Sealed-reader boundary" text with `sweep2/t1_tasl/g5_seal.py:538-566`, `g5_seal.py:610-614` and `g5_job.py:358-396`.

**Not run:** pytest or any other test suite. The packaged executables are unchanged in this diff, so the C15 rehearsal results are Compute's report, not something I reproduced.

I could not open `../t1-claude-review.md` or `../t1-verification.log` because they are outside this session's sandbox. Instead I checked the corrections from the diff of `cb8ddc42` and `ea47ef19`. I have not matched them item by item against the first review's list of minors.

## Corrections confirmed

1. **Amendment table:** a stray blank line split the STOP table and pushed the `gc7rc_forestcover` row out of it. That line is gone, so the table now renders four STOP rows, matching "These four nodes".
2. **C15 attribution:** the text now names both execution commit `42d8a93e…` and report commit `758518b8…`. Before, it cited only one commit.
3. **Reader-boundary description:** this now matches the code.
   - `read_rows` checks schema, plan, duplicates, kind, isolation and code state on every row, including evaluation seeds.
   - `reduce_rows` stops on infrastructure rows and on `ok` values that are non-finite or not numbers.
   - On the train/dev path, evaluation rows return only `evaluation_rows_dropped`.
   - The integrity check goes back through the same access-logged `_open` path.
   - The text also openly says that the verdict and drop count can reflect protected input.
4. **Proposed author disposition:** the boundary section now contains explicit wording and a hard hold on opening any sealed chunk until PLAN §10 settles it. This replaces the earlier "if a separate entry is needed".
5. **Readiness snapshot:** the attribution now reads `local/20261204-01`.
6. **Forest Cover leftovers:** the sibling path, the 9-binding template, the `--addendum-spec …forestcover…` argument and `expected_nodes ∪ {gc7rc_forestcover}` have all been removed. The STOP count is "four" everywhere.

## Minors (none block the package)

- **m1:** The opening paragraph of `POST_G5_READINESS_20261130.md:6-7` still says the update is made "under R1-G5-METAMAZE-EXCLUDED". It should also cite R1-G5-FORESTCOVER-EXCLUDED.
- **m2:** The proposed disposition says the reader exposes "only the validation verdict and drop count" for evaluation seeds. In practice the STOP messages in `g5_job.read_rows` can include an evaluation row's `(unit, seed)` key, for STOP 2, STOP 10, the code-state check and duplicates. They can also include an outcome-kind string that is not a valid kind. Valid kinds and values never leak. Suggest the disposition say that "verdict" includes the STOP text, which may name a run key but no outcome. Alternatively, the author can accept the wording as it is.
- **m3:** The run-final summary cell says "all six server spans have stop records". I could not trace the count of six to a single cited line within this review's scope. Ask the C15 or exact-package reviewer to confirm it against the run-final ledger.

## Still pending (outside this verdict)

- **C15:** a separate tier-E review of the C15 coverage, checking the exact paths, artifacts and before-open canary. The checklist correctly lists the five rehearsal hashes as "pending coverage acceptance".
- **Author actions** (one batch, per the procedure):
  - author settlement of the sealed-reader boundary
  - publication of R1-G5-TAILS-PREREG-AMEND
  - the frozen amendment digest filled into the cell, then an exact-byte re-check
  - signature of R1-T1-LABELS-UNSEAL
- **Production work:** no assembly, release, SFT, arms freeze or gate read until those are done.

This recheck made no edits, used no SSH or network tools and read no protected payloads, credentials or sealed chunks.

## Independent final correction check

**Verdict: PASS, scoped. Exact pin: `fc5304d796564c52d7768d02b27a0c63e20c648e`** (tree `848c6d5370641f869fab4dbefcefd78c4783c43d`).

All three nonblocking minors from the prior review are fixed. Nothing outside that scope changed.

**Pins and ancestry**
- The parent chain runs straight: `fc5304d7` → `ea47ef19` (the reviewed commit) → `cb8ddc42` → `e77ec2f4` → `055d2601` (published).
- The worktree is clean and HEAD equals the candidate.
- From `ea47ef19` to `fc5304d7`, 3 files changed (+12/−6), all in `docs/r1/proposals/`.
- From `055d2601` to `fc5304d7`, 4 proposal files changed. `docs/r1/PLAN.md` and `docs/r1/reports/` have an empty diff, so no signed rows or records changed.

**Blob hashes at `fc5304d7`** (these are git object IDs, not SHA-256)
| File | Blob |
|---|---|
| `POST_G5_READINESS_20261130.md` | `fb54dc95ad1a00a323eda3ac28b5699ff6c74e01` |
| `T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` | `87864e3629c8ab5c21d0baea32865593f9b62d52` |
| `T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md` | `2c0e16804ee13a123c3b5ed24780f5b27022fd84` |
| `G5_TAILS_PREREG_AMENDMENT_DRAFT_20261130.md` | `78e3471e1028aaa587a920f1ffc7b938d603e888` (same as in `ea47ef19`) |

**The three fixes**
1. **Forest Cover authority in readiness:** `POST_G5_READINESS_20261130.md:7` now cites both R1-G5-METAMAZE-EXCLUDED and R1-G5-FORESTCOVER-EXCLUDED. The Forest Cover row exists on published main at `docs/r1/PLAN.md:1858`. It is the author's 4 Dec decision to exclude by STOP, and the C15 rehearsal row at line 1857 points to it.
2. **Raw STOP text can carry run keys or an invalid kind field:** both the bindings body (around line 178) and the proposed tier-E reviewer wording (around line 196) now say this. Both keep raw STOP text in the protected attempt record and publish only sanitized status and metadata. The reader still holds evaluation kinds and values, and zero evaluation rows are released. The bindings no longer say only the verdict and drop count are exposed, which was the over-claim in the old wording.
3. **Direct link to the six-span records:** the checklist row now links to `[run-final-spans]` → `../reports/g5_addenda_run_final_20261203/RECORD.md#server-spans-and-remote-claims`. That heading exists at `RECORD.md:88`. Its table lists 2 + 1 + 2 + 1 = 6 spans, all with `stopped_utc` set, and records that `_remote/claims` is empty with no `final.json` required. That matches the checklist's claim.

**Not checked**
- I did not compute SHA-256 file digests.
- I did not check the GitHub-rendered anchor on a remote. It is a local check against the heading text only.
- I did not read any protected payload or credential, use SSH, edit anything or submit anything.

**Still outside this verdict:** C15 independent coverage, author approvals, and production assembly and release under their own signed rows.
