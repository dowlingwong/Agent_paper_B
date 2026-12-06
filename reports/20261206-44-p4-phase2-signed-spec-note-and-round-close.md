# local/20261206-14 — verified project signature and finalized P.4 phase 2 draft

for: coordinator

Task `local/20261206-14` · tested base `623d34c703088bec6d92d233f013de16d3954d9d` ·
delivery `local-20261206-14-p4-phase2-authorization-minors` @ `ec55a0278d2e5ca80721fcb3330dafcb3c522ee4`.
This closes the Local signing dependency recorded in the [signer handoff](20261206-43-p4-phase2-signer-handoff.md).

- **Project signature verified.** `compute/20261206-11` pushed `p4-phase2-project-signed-20261206` @
  `4b79adc34be97353213ea36217c6b3340f44c43f`. Its sole parent
  `5951ab04013f508d453c6cc114a1b157a2f093bd` is published. The only change is the addition of
  `r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json` with the reviewed
  blob `06dd480d3d28e33773ac95f786cb15091f72c6c6`. The committed signers verify it as
  `r1-p4-phase1-20261128`, ED25519 fingerprint
  `SHA256:4Pw8bY6TGiiEhO0dik670Cj8p0JRCSAgqmiACRKbiA8`.
- **Final unsigned note.** The 4,861-byte [stage draft][note] binds that signed SHA. It keeps
  `approved: false`, the pending author field, the exact PLAN cell, and the reviewed 255
  held-device-hour threshold and run ID. The data caller remains
  `a951e25c430c5626786829f87417dbf76c32fe60`.
- **Independent review.** Tier E **ACCEPTED m1–m3** at
  `e1ee93634eb6541f05f191dd13ac292cf0bf0b81` after closing the missing parser-pin case.
  **16 focused tests passed** in a detached checkout. The synthetic publication accepts 255
  and refuses a stale note hash, a re-published 254 note and a 254 spec. Its earlier release
  prerequisites and production URL check are simulated. Final project signature and note recheck **ACCEPTED** at
  `f8583d80b7a595871be80cf0d9c81b264846475a`. The signed commit subject says
  “author-signed bytes”. The verified signer is the project signer, with author approval pending.
  [Authorization recheck][minors] · [Final recheck][review]
- **Full suite.** Serial `python -m pytest -q -p no:cacheprovider -rfE r1/tests` with fresh
  temporary directories, Python 3.12.8, pytest 9.0.3, torch 2.11.0, LightGBM absent and harness
  `897d83c8efa364ec2fdd37288241cc42e01d7274`. Base: 5,171 passed, 171 failed, 165 skipped, 3 errors.
  Tip: 5,172 passed, 171 failed, 165 skipped, 3 errors. Both had 71 passing subtests.
  All 174 failure and error IDs match, with zero new failures or errors.
  The tested tip `721b4062b6e3474381ecf9f36ab647c968efe1e9` and delivery have identical
  executable and test files. The later commits bind the note and record its recheck.
- **Next.** The coordinator merges the project-signed commit, repeats its simulated
  `authorize()`, and routes the exact stage note for author approval. After approval and
  coordinator publication, Compute gets a separate launch card for
  `trackp-p4-p2-a5-20261206-a`. Check the recorded stage attempts, leases and Paper A waiting-card
  condition before the first Ada fit. No Local compute job was submitted.

## Bindings

| Artifact | SHA-256 |
| --- | --- |
| Exact launch spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Final unsigned stage note | `567fbc7970d74102c2954699310bce0860671f45ae3222e8832d9ef869fac4b7` |
| Exact PLAN-row template line including LF | `c4db4a53019df48d1912854a063a6faf0c4f7d7069edbc9edc24c89948581183` |
| Project public signers | `665fa89aefe6e68e0aa45888169f8492770d8b23c15a72c7828b8e697cbd4ac4` |
| Published data spec | `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb` |
| Final Ada preflight | `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` |
| Signed G.5 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| Independent m1–m3 recheck | `a5140223650348a0cf74e8ecca45718382206a1ed4bc833fe0d7141d68c4253e` |
| Final signature recheck | `8b96e2603e979e0c93665da9664b5d3bb97ea22b2162d24b9e71c794314ee106` |
| Sorted failure and error IDs | `35463d25c0e1f7a1c7a3dc56164ce709f83ea0a2dadd34000e506a188aa6dca5` |
| Full suite base transcript | `d5b3c1d76eb578f31e18bf1880de01905903fa52f7f5fd12d599232eb5bbe374` |
| Full suite tip transcript | `ed3eb17881ee172228c4878409f6194b8c96d3c33290a1ad9a1a44ccb328f315` |

## Queue after delivery

Re-fetched published main `623d34c703088bec6d92d233f013de16d3954d9d`,
queue `e72a960edd22f4e6bcff1617b5100d199d997231`,
Compute `df2213fcfb3777ecfa8b10280e029b33dadd3cd1` and prior Local
`abef7bedbd7aa9055bc8dbc9e72b3f280270e507` after pushing the task branch. No other Local card is ready.

- **Local idle.** P.4 is with the coordinator. Houseprice CPU-set is closed and accepted at the
  TASL-2 run `tasl2-cpuset-mlgym_houseprice-20261128`. The signed three-attempt requirement passed.
  [Houseprice recheck][houseprice]
- **Exp 3.** `compute/20261206-05` is running on Ada. The 20:01Z checkpoint records 8/16 sealed
  campaigns, all exit 0. Check `qwen4-exp3-r2-pilot-20261206.scope` and the ninth attempt
  for Qwen root `33110105`. The two proposer keys are `qwen4-exp3-r2-qwen-20261206` on GPU 5
  and `qwen4-exp3-r2-gemma-20261206` on GPU 6. Compute seals the paired result after the final exit.
- **Pending elsewhere.** Compute recovered the original C15 MINOR-1 synthetic log from its retained
  worktree and verified all 15 manifest entries. The log matches SHA-256
  `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206`. The delta recheck
  is pending at `compute-20261206-06-c15-neg-inf-logfix` @
  `12f1f85181788156813c8546797278305a924c49`. [Compute report][compute]
- **Blocked.** TASL-7 NVML remains with the host owner. Arms freeze awaits selected and
  calibrated A5 artifacts and secondary-arm bindings. The gate and D.3b have separate release,
  smoke and launch conditions. The previous held HTCondor job `760193.0` is Paper A.
- **Completed elsewhere.** A3/A1/A2 fits in deepthought session `arms-t1-fits-20261206` and the
  Ada phase-2 metadata jobs `p4p2-final-preflight-20261206` and `p4p2-final-guard-20261206`
  are complete and reviewed. Writer manuscript `32cea0b559e257cb25e3a50941c364d2e7eea974`
  awaits coordinator review.

**Decided alone.** Used isolated writable Git metadata after the assigned worktree could not
write its shared `FETCH_HEAD`. Preserved the existing G.5 work and used the documented TASL-2
signer route. Local used synthetic fixtures and public bindings.

[note]: https://github.com/dowlingwong/Agent_paper_B/blob/ec55a0278d2e5ca80721fcb3330dafcb3c522ee4/docs/r1/authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261206.md
[minors]: https://github.com/dowlingwong/Agent_paper_B/blob/ec55a0278d2e5ca80721fcb3330dafcb3c522ee4/docs/r1/reviews/P4_PHASE2_AUTHORIZATION_MINORS_RECHECK_20261206.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/ec55a0278d2e5ca80721fcb3330dafcb3c522ee4/docs/r1/reviews/P4_PHASE2_PROJECT_SIGNATURE_RECHECK_20261206.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/d173ceb388f55fd91966fa6b080cdb0f8d1a658d/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md

[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/df2213fcfb3777ecfa8b10280e029b33dadd3cd1/reports/20261206-37-p4-sign-and-c15-logfix.md
