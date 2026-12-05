# Independent tier-E review: T1 node-spec canonical digest fix (`compute/20261205-01`)

| Field | Value |
|---|---|
| Candidate branch | `compute-20261205-01-t1-node-spec-fix` |
| Candidate tip | round 1 `4694361e6cd15303406e857bb9048e88ef457a7a`; **round 2 `c538edc4d76852a930abfed9549ee3b00edc61a3`** (delta recheck at the end) |
| Base (published `main`) | `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7` (merge-base of the candidate, verified) |
| Diff reviewed | `git diff 96c50f3c...4694361e` (7 files; code: `sweep2/t1_tasl/g5_assemble.py`, tests: `r1/tests/test_t1_node_spec_canonical.py` (new), `r1/tests/test_t1_g5_seal.py`) |
| Reviewer | independent Claude tier-E session (routed by the coordinator under R1-T1-FIX-ROUTE); fresh clone, not the author checkout |
| Scope | desk review of committed bytes, synthetic tests, harness source and published node-spec blobs (`git show`); no sealed payload, seal archive, label, audit value or credential opened |

Code-Commit: a481d13c239b778ece63e638fc24a8195c9aaca2

(Round 1 was reviewed at code commit `d0692aa06445a437ef8333f227cf1fa5204f9d7c`; the round-2 code commit is
`a481d13c239b778ece63e638fc24a8195c9aaca2`. Sections up to "What I did not do" are the round-1 review, unchanged
except for this header and the round-1 verdict line, which is relabelled so the file has one final verdict.)

## Summary

The code fix itself is correct: the canonical rule is byte-for-byte the harness's `_canonical_sha256` pipeline,
it reproduces all nine signed `node_spec_sha256` values from the real pinned blobs, mismatch / missing / invalid
YAML all still STOP, and the whole-roster preflight runs before every sealed read in both `derive()` and
`_derive_runs()`. The candidate is **not accepted** because it introduces one new deterministic test failure in
the existing suite (`test_t1_g5_addendum.py`), which the record's "zero new failures" claim missed because that
file was not run. The record also edits the signed release-package file in place (its whole-file sha256 is the
one PLAN §10 cites for the signed batch) while claiming the signed package is not edited. Both are small to fix.

## Findings

### BLOCKING

**B1. New suite failure: `r1/tests/test_t1_g5_addendum.py::test_release_routes_mlgym_to_primary_and_1gc_to_own_output`.**
`sweep2/t1_tasl/g5_assemble.py:787` (new `node_spec_preflight` call in `_derive_runs`) runs before the test's
mocked `derive`. The test's synthetic base spec has no `nodes` key (it mocks `derive`, `_addendum_specs` and
`SealedTree`, but not the new preflight), so `S.node_entry` raises `KeyError: 'nodes'`
(`g5_assemble.py:184` → `g5_tasl.py:404`). It passes at base `96c50f3c` and fails at the candidate,
deterministically (not an environment failure). RECORD.md §2 (line 39) reports "zero new failures" but lists
only `test_t1_g5_seal.py`, `test_t1_g5_tasl.py`, `test_t1_g5_p11.py` and `test_c3_release.py`; the addendum
test file, which is the one test that drives `_derive_runs`, was not run. The code behaviour is the intended one;
the fix is to monkeypatch `AS.node_spec_preflight` in that test (it already mocks `derive`) — preferably with a
recording fake that asserts it was called for the base roster and for each addendum node before the first
`derive` call (this also closes M3 below). Re-run the file and report it.

### MAJOR

**M1. The signed release-package file is edited in place; the record says it is not.**
`docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` (new section at lines 72–99 and changed diff
base at line 139). PLAN §10 (line 1863, "4 December 2026 (a)") records the signed batch as "Package:
`…/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` §"Unsigned signing batch" (sha256 `13badbba…`)", and the
signing-batch review (`T1_RELEASE_SIGNING_BATCH_REVIEW_20261204.md`, "Release bindings and procedure") shows
`13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` is the **whole-file** sha256. I verified the
file hashes to `13badbba…` at `6100e60d`, `e6323546` and base `96c50f3c`, and to
`cc84a61e583d293f7d0b30994f710a686c7536f63528dc973ca79fff8cce09a5` at the candidate. The §"Unsigned signing
batch" bytes themselves are unchanged (section-only sha256 `873a83a6…` at both commits), and the three PLAN
decision cells are untouched, so no signed **cell** changes. But after merge the published file no longer
matches the hash the signing row cites, and RECORD.md §6.3 (line 116) says "Do not … edit the signed package"
while this commit does exactly that. Either (a) keep the signed file byte-identical at `13badbba…` and carry the
delta (new diff base, new C15 manifest, preflight snippet) in a separate file — the record already has it — or
(b) keep the edit but state explicitly in the record that the package's cited hash changes and route that to the
author confirmation. (a) is cleaner.

**M2. "No author re-signature is indicated" (RECORD.md line 114) understates R1-T1-FIX-ROUTE.**
R1-T1-FIX-ROUTE (PLAN line 1876) says "Any change to the signed T1 cells or pins returns to the author". The
signed batch relies on pins carried by the package, not only the cells: the executable-diff base `a70c8872…`,
the C15 candidate-code manifest `8f36c16d…` (and the "P11 C15 coverage ACCEPTED WITH MINORS at `09574f9e`"
named in the signing note), and R1-G5-T1-TRAINDEV-SEALED-READER's "reviewed **pinned** … assembly … paths".
This fix necessarily changes two of those pins (`g5_assemble.py` `fca6b80d…` → `602eda8a…`; manifest
`8f36c16d…` → a new accepted manifest). The cells' text need not change, but the pin change should go to the
author in the "one short confirmation" the original card (`tasks/local/20261205-01…`, last paragraph) already
anticipates, together with the C15 re-coverage authorization (see §C15 below). The record should say so rather
than conclude no author action is needed.

### MINOR

**m1. `node_spec_preflight` discards the git return code** (`g5_assemble.py:226`). A failed `git show` is passed
on as `raw=b""`, and `node_metric` then treats it as a fetched blob (`rc = 0`, line 201). It still STOPs —
`canonical(b"")` is sha256 of `null` (`74234e98…`), which no signed value equals, and the DIRECTION/SUITE check
(line 212) refuses an empty text — so nothing is silently accepted. But the "missing spec" STOP now depends on two
incidental properties rather than the return code. Pass `rc` through (e.g. `node_metric(spec, node, raw=raw,
rc=rc)`, or raise the missing-spec STOP in the preflight). `test_missing_spec_stops` only exercises
`node_metric` with `git=`, not the preflight path.

**m2. `derive()` trusts a caller-supplied `metrics` without checking coverage before the first seal read**
(`g5_assemble.py:670–676`). With `metrics` supplied, a node absent from it would surface as `KeyError` only after
`sealed_run_checks()` and that node's `sealed_node()`. Today's only caller (`_derive_runs`) always supplies the
full roster (I traced: `noise_by_node` returns exactly the row's `g1b_summaries` keys, and the preflight is run on
those same keys per spec), so this is not reachable now. A one-line guard (`if set(noise) - set(metrics): raise
Stop(...)`) before `sealed_run_checks` would make the ordering invariant local to `derive()`.

**m3. The ordering test covers `derive()` only, not `_derive_runs()`** (`r1/tests/test_t1_node_spec_canonical.py:120–144`).
It shows a later node's mismatch stops before `sealed_run_checks`/`sealed_node` inside one `derive()`. It does not
show that an **addendum** node's mismatch (e.g. Titanic) stops before the primary `derive()` opens the main seal,
which is the eight-node property the record claims. The B1 fix is a natural place to add it.

**m4. The release-procedure preflight is in RECORD.md §5 only.** Task item 2 asked to "add that preflight to the
release procedure against the eight pinned production blobs". The snippet is correct — I ran it at the candidate
against the real pinned blobs (git calls redirected to a harness clone, see below) and it printed eight PASS lines
with the expected directions and suites (`mlgym_houseprice` minimize, the rest maximize) — but it is not in the
TASL-2 command sequence of the package. When M1 is resolved, put it in the delta file the release runner follows.

### NIT

- n1. `canonical_node_spec_sha256` hashes non-mapping YAML too; the harness's `from_mapping` refuses a non-mapping
  root. Harmless (no signed value is such a digest; mismatch STOPs), but a `isinstance(payload, dict)` STOP would
  mirror the harness.
- n2. YAML with non-string keys that `json.dumps(sort_keys=True)` cannot order (e.g. `{1: a, "b": c}`, date keys)
  raises an uncaught `TypeError` instead of a `Stop`. Fail-closed, and identical to the harness, but only
  `yaml.YAMLError` is mapped to the STOP message (`g5_assemble.py:206`).
- n3. `metric_direction`/`suite` are still read by regex from the raw text (`g5_assemble.py:210–214`), while the
  digest now binds only the parsed payload. Since the blob is fixed by the pinned commit this cannot drift, and every
  divergence I could construct (quoted values, duplicates, comments, flow style) STOPs rather than misreads; reading
  them from the parsed payload would tie the value to the bound object.
- n4. `test_canonical_rule_is_the_harness_rule` checks the candidate against the test's own restatement, not the
  harness source. That is acceptable given this review checked the harness source directly (below).

## Check 1 — the canonical rule is the harness's rule

Harness source obtained: the coordinator's `harness9b` checkout contains `cbf7a003` and `ccdb3774` but not
`d2ce4701`; I fetched `d2ce4701faf03f00efaf9c475879acf213411d3b` into a separate bare clone of
`github.com/dowlingwong/autoresearch_harness` in my scratch area (read-only use). At all three pinned commits
(`cbf7a003…`, `d2ce4701…`, `ccdb3774…`), `src/autoresearch/trackg/node_template.py` has the identical helper:

```python
def _canonical_sha256(payload: Mapping[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
```

with `raw_sha256=_canonical_sha256(payload)` in `TrackGNodeSpec.from_mapping` (payload not mutated beforehand) and
`payload = yaml.safe_load(Path(path).read_text(encoding="utf-8"))` in `load_trackg_node_spec`. The candidate
(`g5_assemble.py:177–179`) uses the same `json.dumps` arguments and UTF-8 encoding; the only difference is
`yaml.safe_load(bytes)` against `yaml.safe_load(str decoded as UTF-8)`.

- **Real blobs.** With the candidate's `canonical_node_spec_sha256` on the actual blobs
  (`git show <g5_commit>:<spec_path>`): all seven main nodes and the AR control (`ccdb3774`) at `harness9b`, and
  `mlgym_titanic` at `d2ce4701` in my clone, give **canonical MATCH, raw DIFFERS** against the published specs'
  `node_spec_sha256` — the same 9/9 as the STOP record's `node_spec_canonical.tsv`.
- **Edge cases**, harness pipeline (temp file → `read_text` → `safe_load` → harness helper) against the candidate
  on bytes: identical digests for plain, unicode (non-ASCII, CJK), UTF-8 BOM, YAML dates/timestamps
  (`default=str`), duplicate keys (last wins in both), key order, `.inf`/`.nan`, list root, scalar root, empty
  document, comment-only difference, integer keys and `!!binary`. Invalid UTF-8 raises `ReaderError`
  (a `YAMLError` → STOP). Mixed/non-string keys raise `TypeError` in both (n2). A UTF-16 blob would decode in the
  candidate but not the harness; it would then fail `raw.decode()` — not reachable with the pinned blobs.

## Check 2 — no path silently accepts

Mismatch → STOP (line 208); `git show` failure via `node_metric(git=…)` → STOP (line 202); `git show` failure via
the preflight → STOP through the digest/regex checks (m1); invalid YAML → STOP (line 206); missing
direction/suite → STOP (line 212). The raw-blob digest, the old convention, now STOPs
(`test_raw_blob_digest_is_refused`). No exception path returns a metric record.

## Check 3 — ordering

`assemble()` (line 864) and `verify_evidence()` (line 917) both reach sealed bytes only through `_derive_runs()`;
before it they read the spec, release locks, readings and (verify) the received table `build.json`, none of them
sealed. In `_derive_runs()`: `_addendum_specs()` (published-spec hash checks, `SE.sealed_run()` which is only a
path join, `SE.addendum_binding()` on the spec dict) → **whole-roster preflight for base nodes and every addendum
node (lines 787–789)** → `SE.SealedTree(...)` (constructor only sets `root`, no I/O) → `derive()`. In `derive()`:
readings check → `check_seal_mode` → `noise_by_node` (committed G.1b copies, guarded by `N._refuse_sealed`) →
`tail_law` → preflight if `metrics is None` → `sealed_run_checks()` (first `verify_sealed`) → per node
`sealed_node()` → `read_node()`. No other module calls `node_metric`, `sealed_node`, `sealed_run_checks` or
`derive` (repo-wide grep), except the C15 `synthetic.py` monkeypatch discussed below. Moving `sealed_run_checks`
after `noise_by_node`/`tail_law` only changes which STOP fires first when several apply; it accepts nothing new.

## Check 4 — tests, base vs candidate

Interpreter `/Users/wongdowling/anaconda3/bin/python3.11 -B -m pytest -q -p no:cacheprovider`,
`AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b`; base worktree at `96c50f3c` with the new test file
copied in.

| Set | Base `96c50f3c` | Candidate `4694361e` |
|---|---|---|
| `test_t1_node_spec_canonical.py`, `test_t1_g5_seal.py`, `test_t1_g5_tasl.py`, `test_t1_g5_p11.py`, `test_t1_g5_addendum.py`, `test_c3_release.py`, `test_t1_features.py` | 41 failed, 372 passed, 1 skipped | 36 failed, 377 passed, 1 skipped |
| `test_t1_d7_diff_b.py`, `test_c3_arms_freeze.py`, `test_t1_tasl_g1b_x.py`, `test_trackp_p4_phase2.py`, `test_trackp_t1_prompt.py` | 34 failed, 208 passed, 1 skipped, 3 errors | identical IDs |

Failure-ID comparison, first set: 35 failures common to both (pre-existing macOS/host environment failures and the
known `test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan`). **Only at base**: six of the eight
new tests (`test_canonical_rule_is_the_harness_rule`, `…passes_where_the_raw_blob_digest_was_signed`,
`test_raw_blob_digest_is_refused`, `test_reordered_yaml_is_the_same_canonical_spec`, `test_invalid_yaml_stops`,
`test_preflight_checks_the_whole_roster_before_any_seal_read`) — so they do fail on the old code. The other two
(`test_altered_yaml_stops`, `test_missing_spec_stops`) pass at both, as expected for STOP-preservation tests.
**Only at candidate**: `test_t1_g5_addendum.py::test_release_routes_mlgym_to_primary_and_1gc_to_own_output` (B1).

`test_t1_g5_seal.py` fixture change (lines 225, 548): the synthetic node YAML's signed digest is now computed with
`A.canonical_node_spec_sha256` instead of raw sha256. This is legitimate: it aligns the fixture with the production
convention, the node YAML bytes and every assertion are unchanged, and a fixture still carrying the raw value
would (correctly) STOP. It does not mask a failure: the `test_t1_g5_seal.py` failure set is identical at base and
candidate.

## Check 5 — release-package hashes and signed cells

| Item | Recomputed sha256 | Record claim |
|---|---|---|
| `sweep2/t1_tasl/g5_assemble.py` @ candidate | `602eda8ad18258d007efcea8d1e11f27a5e4a1c4d383610c8c5e725334c2ccd7` | matches |
| `g5_assemble.py` @ base and @ `a70c8872` | `fca6b80d4f8f2b24a57fde0f06ebe45b5534ccc78c9811d11f21f0d989cfa4f3` | matches |
| new `candidate-code.sha256` | `636359788e34f538ef1b996aaca8a9a0227a24950f1d1e8c5e5f8704544be36a` | matches; all 7 entries verify at the candidate; only the `g5_assemble.py` line differs from the accepted C15 manifest (`8f36c16d…`, re-verified) |
| `RECORD.md` | `0c088c429c5bce7d6d8188ae3c1dcc87c1ce62b8edc918bc75c935de45700ab2` | matches; `MANIFEST.sha256` verifies |
| bindings draft, whole file, base → candidate | `13badbba84d2bdc3…` → `cc84a61e583d293f7d0b30994f710a686c7536f63528dc973ca79fff8cce09a5` | not stated (M1) |
| bindings draft §"Unsigned signing batch" (section bytes) | `873a83a6c9eabfcd…` at both | unchanged |

`docs/r1/PLAN.md` is not touched by the candidate. The three signed cells `R1-G5-TAILS-PREREG-AMEND`,
`R1-G5-T1-TRAINDEV-SEALED-READER` and `R1-T1-LABELS-UNSEAL` (PLAN lines 1867–1869) are byte-identical; none binds
a hash of `g5_assemble.py` (the train/dev cell binds `release.py` @ `8af98215`, unchanged). The claim "no signed
PLAN §10 cell changes" is **correct**; the package-hash and pin consequences are M1/M2. The edited command sequence
keeps the old C15 manifest check (`8f36c16d…`), so it will — intentionally — refuse the candidate until a new
manifest is accepted; that is stated correctly in the new section.

`git diff d0692aa0 4694361e` touches documentation only (the record commit does not change code), so the
proposed executable-diff base `d0692aa0` is consistent with the reviewed code — but it must be re-pinned to the
corrected code commit once B1 is fixed, since that fix will be a new commit (test-only, so `sweep2/` stays
identical and the diff check itself is unaffected).

## C15 re-coverage assessment

The record's account of why C15 missed the defect is correct: `docs/r1/proposals/g5_p11_c15_20261203/synthetic.py`
line 129 sets `node_spec_sha256=sha(metric)` (raw blob), and lines 131–133 wrap `A.node_metric` with a fixture git,
so the lane agreed with the defect by construction.

The accepted SPEC (`SPEC.md` sha256 `b18c552b…`, companions at `fa155bef`) **cannot be re-executed unchanged** on the
fixed main, for three independent reasons:

1. its preflight runs `git diff --exit-code 247a59b7… "$PUBLISHED" -- r1/c3 sweep2/t1_tasl … r1/tests/test_t1_g5_seal.py`,
   and the fix changes `sweep2/t1_tasl/g5_assemble.py` and `r1/tests/test_t1_g5_seal.py`;
2. its author-row guard exits `STOP` if `R1-T1-LABELS-UNSEAL` is present in PLAN, which it now is (signed 4 Dec);
3. with raw fixture digests the synthetic lane STOPs on the canonical comparison. Note also that the
   `node_metric` monkeypatch no longer seams the fetch: `node_spec_preflight` calls `_node_spec_blob` with the
   real `G._sh` first (against the fixture's non-existent `harness_dir`), and the wrapper ignores the `raw`
   it is handed and refetches.

Empirical check (synthetic only, private scratch, SPEC preflight bypassed, `synthetic.py` run directly): at base
`96c50f3c` the lane exits 0 (both cases). At the candidate it first refuses in fixture setup because the G.5 code
differs from `origin/main` (`release_checks._g5_unpublished` — expected for an unpublished candidate); in a
throwaway clone whose `refs/remotes/origin/main` I set to the candidate it gets past setup and exits 1 with
`STOP: mlab_cifar10's node spec at the G.5 commit is missing or differs from node_spec_sha256` raised from
`_derive_runs` → `node_spec_preflight` (`g5_assemble.py:787`/`226`) — i.e. before any `derive()` / sealed read,
which incidentally confirms the new ordering on the C15 fixture too. So C15 must be re-run with an amended fixture.

Minimal re-coverage of the changed executable: the **synthetic lane only** (the metadata lane, `roster.py`, does not
import `g5_assemble` and is unaffected) under a revised SPEC/companion set that changes only (a) the fixture digest
to the canonical rule; (b) the seam, from wrapping `node_metric` to a fixture `git` / `_node_spec_blob`, so
`node_spec_preflight`'s own fetch runs; (c) one negative control — one main node and, separately, the addendum node
carrying the raw digest — that must STOP in `assemble` before `sealed_run_checks` / any access-log line;
(d) the base pin moved to the published fix commit; (e) the author-row guard adjusted to tolerate the signed T1
train/dev row while still refusing the test row. Then an independent coverage review, a new candidate-code
manifest, and replacement of the `coverage=`/`printf` pins in the release procedure.

**Fit with `R1-G5-P11-C15-REHEARSAL`:** it does **not** fit as written. That row authorizes executing "the
independently accepted spec `…/SPEC.md` (sha256 `b18c552b…`), with its reviewed companion files at Git commit
`fa155bef…`"; every workable re-coverage changes `SPEC.md` and/or `synthetic.py` and therefore those bound bytes.
The rehearsal's substance (synthetic fixtures only, no real label, no live sealed read) is unchanged, so this is a
narrow re-authorization rather than a new policy: a short author confirmation naming the revised SPEC sha256 and
companion commit, which can be combined with the M2 pin confirmation. Until then, the release preflight correctly
keeps refusing the new executable.

## What I did not do

No sealed payload, real seal archive, label/audit value or credential was opened; nothing under `~/.paperb-coordinator`
was modified (read-only `git show` from `harness9b`); the author checkout was not used; the candidate was not edited.
The full suite was not run (the coordinator runs it).

Round-1 verdict: NOT ACCEPTED @ 4694361e6cd15303406e857bb9048e88ef457a7a

## Delta recheck of round 2

Scope: `git diff 4694361e..c538edc4` — two commits. `a481d13c` ("keep git rc, cover addendum preflight order
(B1 m1 m3)") changes only `sweep2/t1_tasl/g5_assemble.py` (+5/−4), `r1/tests/test_t1_g5_addendum.py` (+15) and
`r1/tests/test_t1_node_spec_canonical.py` (+32). `c538edc4` ("keep the signed package byte-identical, pins to the
author (M1 M2 m4)") is documentation only: `git diff a481d13c c538edc4 -- sweep2 r1` is empty. It restores the
bindings draft, adds `RELEASE_DELTA.md`, and updates `RECORD.md`, `MANIFEST.sha256` and `candidate-code.sha256`.
Merge-base with published `main` is still `96c50f3c` (`origin/main` unchanged at review time). Same constraints as
round 1: own scratch clones, no sealed payload, `harness9b` used read-only.

### Round-1 findings

| Finding | Status | Evidence |
|---|---|---|
| **B1** new failure in `test_t1_g5_addendum.py` | **Resolved** | The test now monkeypatches `AS.node_spec_preflight` with a recording fake and asserts the exact calls — `("mlgym_fmnist",)` for the base roster, then each addendum node on its own — and that every preflight comes before the first `derive`. It passes at the candidate. **Mutation check:** in a throwaway clone at `c538edc4` I removed the `_derive_runs` preflight (`g5_assemble.py:788–790`). This test and the new `test_addendum_node_mismatch_stops_before_the_main_seal_opens` then both fail; restoring the file makes both pass. So the mock is meaningful, not a bypass. |
| **M1** signed package edited in place | **Resolved** | `docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` at `c538edc4` hashes to `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96`, the hash PLAN §10 cites; `git diff 96c50f3c c538edc4` on it is empty. The delta now lives in `RELEASE_DELTA.md`. |
| **M2** pin changes and the author | **Resolved** | `RELEASE_DELTA.md` §2 and `RECORD.md` §4/§6 both state that two pins change (executable-diff base `a70c8872…` → `a481d13c…`; C15 manifest `8f36c16d…` → `ba44d787…`). They say these go to the author in one short confirmation under R1-T1-FIX-ROUTE, together with re-authorizing a revised C15 synthetic-lane SPEC. "No author re-signature is indicated" is gone. The C15 reasoning (three reasons the accepted SPEC cannot be re-run; narrow re-authorization; independent re-coverage review first) matches this review's C15 section. |
| **m1** preflight dropped the git rc | **Resolved in code** | `node_metric(..., raw=, rc=)` and `node_spec_preflight` passes `rc` (`g5_assemble.py:191–203`, `227`). A discriminating probe: signed digest set to `canonical(b"")` (sha256 of `null`) with `git show` exiting 128. Round 1 got past the digest check and only stopped at the regex ("must name metric_direction…"); round 2 stops at the return code ("missing or differs"). See n5 for the test. |
| **m2** `derive()` coverage guard for supplied `metrics` | **Open (MINOR, not reachable)** | Unchanged. As in round 1, `_derive_runs` always supplies the full roster, so this stays a defence-in-depth suggestion, not a condition. |
| **m3** addendum ordering test | **Resolved** | New `test_addendum_node_mismatch_stops_before_the_main_seal_opens`: an addendum node with the raw digest STOPs in `_derive_runs`, with `derive` and `SealedTree` patched to fail if reached. It fails at base (where `SealedTree`/`derive` come first) and under the mutation above. |
| **m4** release-procedure preflight | **Resolved** | `RELEASE_DELTA.md` §3 (corrected diff command) and §4 (metadata-only preflight) are where the release runner is pointed. I re-ran the §4 snippet at `c538edc4` against the real pinned blobs (git redirected to my harness clone): **8 PASS**, roster equals the signed row's eight nodes, `mlgym_houseprice` minimize and the rest maximize. |
| n1–n4 | Open (NIT) | Unchanged; none affects acceptance. |

### Recomputed hashes (round 2)

| Item | Recomputed sha256 | Record claim |
|---|---|---|
| `sweep2/t1_tasl/g5_assemble.py` @ `a481d13c` = @ `c538edc4` | `79fc97d48ea8e67cd77052a94e0a64cd0a51a1d79f6cb70489a798b23d0f3ff7` | matches |
| `candidate-code.sha256` | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` | matches. All 7 entries verify at `c538edc4`; only the `g5_assemble.py` line differs from the accepted C15 manifest `8f36c16d…` |
| `RECORD.md` | `9e43d95406a00b2093d7a43dbc7687a56f499cc4bdb1e138dfdea2a65bcc0726` | matches (`MANIFEST.sha256` verifies) |
| `RELEASE_DELTA.md` | `6de07fff17fa5a3ba09a714efd1b6f0e4373a73147438de6d352af65dde2a5c3` | matches (`MANIFEST.sha256` verifies) |
| Bindings draft (signed package), whole file | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` | byte-identical to `main` |
| `docs/r1/PLAN.md` | no diff vs `96c50f3c` | the three signed cells are unchanged |

Round-2 code commit: `a481d13c239b778ece63e638fc24a8195c9aaca2`. The proposed diff base equals this commit, and
`git diff a481d13c c538edc4 -- sweep2/…` is empty, so the corrected executable-diff preflight is consistent with
the reviewed code.

### Tests, base vs candidate (round 2)

Same interpreter and `AR_HARNESS_ROOT` as round 1. I ran every `r1/tests` file that references `g5_assemble`:
`test_t1_node_spec_canonical`, `test_t1_g5_addendum`, `test_t1_g5_seal`, `test_t1_g5_tasl`, `test_t1_g5_p11`,
`test_t1_features`, `test_c3_arms_freeze`, `test_t1_d7_diff_b` and `test_trackp_t1_prompt`. I also ran
`test_c3_release` (which imports it through `release_checks`), `test_t1_tasl_g1b_x` and `test_trackp_p4_phase2`. Base
is the `96c50f3c` worktree with the round-2 `test_t1_node_spec_canonical.py` copied in; each tree runs its own
version of every other test.

| | Base `96c50f3c` | Candidate `c538edc4` |
|---|---|---|
| Totals (12 files) | 77 failed, 579 passed, 2 skipped, 3 errors | 69 failed, 587 passed, 2 skipped, 3 errors |

Failure/error IDs: **72 common to both, 0 only at the candidate.** The 8 only at base are 8 of the 9 new canonical
tests; only `test_altered_yaml_stops` passes at base. `test_t1_g5_addendum.py` has no failure at the candidate.
The common failures are the pre-existing host-environment ones and the known
`test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan`. The coordinator's full-suite run is separate.

### Remaining findings (round 2)

- **m2 (MINOR, carried over, not a condition):** an optional coverage guard on `metrics` in `derive()` before
  `sealed_run_checks()`.
- **n5 (NIT):** the new preflight assertion in `test_missing_spec_stops` does not tell round 1 and round 2 apart. All
  nine round-2 canonical tests pass against the round-1 code at `4694361e`, because a failed fetch also STOPed in
  round 1, through the digest. A signed digest of `canonical(b"")` with a failing `git show`, expecting the
  "missing or differs" message, would pin the rc handling (probe above).
- **n6 (NIT):** `RECORD.md` §2 says "8 of the 9 fail at the unmodified base (the two STOP-preservation tests pass
  at both)". 8 of 9 is right, but only one test (`test_altered_yaml_stops`) passes at base, because
  `test_missing_spec_stops` now also calls `node_spec_preflight`.
- **n7 (NIT):** the new diff base `a481d13c` must be a published ancestor of the release checkout, so publish this
  branch with a history-preserving merge, as this repo does, not a squash. Otherwise re-pin.

### Preconditions that stay outside this acceptance

This acceptance covers the code correction and its package delta only. Before the T1 train/dev rerun, still needed:
(1) publish the fix; (2) a revised C15 synthetic-lane SPEC/companions (canonical fixture digests, a git/blob seam
instead of the `node_metric` wrapper, a raw-digest negative control for a main node and for the addendum node,
the moved base pin, a row guard tolerating the signed train/dev row), its execution and an independent coverage
review, producing the accepted manifest that replaces `8f36c16d…` in the package's `coverage=`/`printf` check;
(3) the author's short confirmation of the two pins and of the revised C15 SPEC, since it falls outside
`R1-G5-P11-C15-REHEARSAL`'s exact SPEC/`fa155bef` scope. Until (2) is accepted, the package's existing C15 check
correctly refuses the new executable.

FINAL VERDICT: ACCEPTED WITH MINORS @ c538edc4d76852a930abfed9549ee3b00edc61a3
