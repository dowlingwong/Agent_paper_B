# Remote branch inventory — 30 Nov 2026

Task `local/20261130-07` · published main `7bfa1c902d9a6054e45117faa1e98e24a88551ed`.
Snapshot captured 2026-11-30T01:00:50+00:00 from `git ls-remote --heads --tags origin`.
Raw advertised-ref snapshot SHA-256 `0746a5e4de5987ba901366fbbaf6135b9d94881799a615ae65efa241df22bb1b`.
Coordinator and report bases `be147623e681f149d49eb8f833965902bc9fe684` and `e2b2d8e8efcbb67dffcc732f470716c707002642`.

488 branches. 410 merged, 78 unmerged. 131 retirement candidates.

Merged means the exact advertised tip is an ancestor of this published main.
Owner reflects an explicit role ref, the prior branch register, or a naming inference.
Coordinator triage means the branch owner needs confirmation.

A retirement candidate requires owner confirmation, signed-note and job/worktree
reference checks, and the author's explicit decision. Verify the exact remote tip
and its recovery point again from a fresh clone immediately before any retirement.
A moved tip returns for review. Unmerged branches and local checkouts stay in place.
The available worktree register is the shared Mac checkout's Git metadata.
Remote worker checkouts and jobs remain for their owners to confirm.
The prior protection dispositions are carried forward. The reference scan
includes current PLAN, branch index, launch notes, next-phase runbook,
coordinator STATE and AUTHOR, plus 29–30 Nov worker reports and task cards,
at the advertised ref tips in this snapshot.
[Branch policy](../BRANCHES.md) · [Previous audit](REPO_HYGIENE_AUDIT_20261126.md)

Recover a main-ancestor tip by fetching main, checking that it contains the listed
SHA, and creating a local branch at that commit. For a verified tag, fetch the tag
and verify the peeled commit equals the listed tip. For a kept live ref, fetch the
ref and verify the listed tip. An archival tag or verified bundle must anchor
an unmerged tip before any future retirement. This inventory made no ref changes.

## Branches

| Remote branch | Exact tip | Owner basis | Merged | Proposed disposition | Recovery route |
|---|---|---|---|---|---|
| `author-ar-py-20261122` | `52f4e3e564d85b61b38068112d3c8ca09d2cb424` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-arms-g5-20261123` | `89899f765fc4134c05897bf079ced3ecb95314f2` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-compat-i2disk-20261122` | `1402f466497c29638c53a3397f44ab9a3e6717ec` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-compat-scope-20261123` | `854f87a388bd200c33298e262f0de36c81ac5b37` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-d8-confirm-20261117` | `26177d82904e8e72802ddf985ff35ffe0aaea479` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261116` | `04ce814c4e0a4fd0366cdf79086faabea24d368c` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261116b` | `025bfc16477a3911ea461d7a6cfc85f3ea523d66` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261116c` | `65d8d5bb6824d3d3c398a77f27e74be869aef4e7` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261117b` | `45fb94cc8bfe9aafea8d57b45aaf06d19a3e0a44` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261118` | `ca3e60fd12704800be23dfea3bd736a99bad43fa` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261119` | `de3de54fd22dcdd86215be0924307e36a64ed08b` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261119b` | `bf1bcad69caafbde443d1d574171cbc67753eedb` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261119c` | `bab65f527c6b388d6c0fb67d40c1ecab4e2c5058` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261120` | `94db94bb5c0f4061cc111fdbfb719f6d18e6e9be` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261120b` | `2c1888dfb8e85aedfaa2cf8760c7ed3f5ef25fd0` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261121` | `a0ddf5cc34616f4f338ba5f3cbf406003ba3df5d` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261121b` | `f6baf12caff2307896c5d2c4f3af05f09bd4fe01` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261121c` | `985dd45d90e5a0183a31a149886bd0f1cc233699` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261121d` | `adeccc291a6e1178cc91dafcf8d852c3bd2b92c1` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-decisions-20261122` | `9c2979a2273af80d5ec14276e52edeeb0141eff3` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-g1b-ar-note3-20261122` | `9f23fea8d7a3e14d0133d20c8b0f1702144fa409` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-g5-batch-20261123` | `9e207d3f94b7d240740f4378d19dba4ebbb0b026` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-g5-decisions-20261122` | `3c3f822aaa839958a8754ffdcfa09a51e7699107` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-minsub-20261122` | `d49cdcd2d2ceb920026aa492b4c253c7b0aa357c` | Author (name inferred) | no | Keep authority/protected | Keep `refs/heads/author-minsub-20261122` pinned until archived |
| `author-minsub-mergeready-20261123` | `280915ee9e2050371a0b0af260883f7fdf39d437` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-note2-20261124` | `3024db3f8c9aa806c5c3458426e55d63d09edcab` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-postfreeze-20261124` | `76a3c71fe94082e0c1274a1200c7e103a06b90bf` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-release-sweep1-merge-20261123` | `000ac3b1bedc592bca0c2dc35544233c1d315c18` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-release-traindev-merge-20261122` | `dc9ad88a64d0430b481661fd78f7bbda4aed19fa` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-s2-b2-go-20261122` | `815375ee5521391b51a9c27692779b6c444a42f0` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-s2-release-20261122` | `26532dd64b94b01dee71063168a95ab38ef43b67` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-s2-retry-20261122` | `c870179d663a6d51b471e01055aeb325ba2d4d4a` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-sweep1-compat-merge2-20261123` | `3522e59bf52e738c92981a1ffde67527059f071b` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-t1-feat-20261123` | `73e59b1be00edebb210ffb5f17900e1ba0bbeead` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-t1-scope-20261125` | `5d4f1b09a00976878136411edc5b935666b8ac5c` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-t1a5-v22b-20261123` | `44c3d80e6202030e6aeef7a62d672a402f92884d` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-tasl-chain-pub-20261122` | `5a85adf916bd9f2a020ffea36b381da0145a4793` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `author-v22-20261123` | `577bee4f9ec6b5c017cd681c60fe461a7d143f54` | Author (name inferred) | yes | Keep authority/protected | Published main ancestry |
| `b2-import-provenance-20261118` | `6340bdad6f691d5be0ca3c70de4e5d528638c086` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `cluster-resource-card-20261126` | `020c666589b18c82690a1b6d7a42284309977821` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `codex/ada-probe-d3-htcondor-20261127` | `d0ae3a9d7118a457d913a2e6cd5ce60bfa8c6b85` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `codex/author-ada-e0-corrected-20261127` | `62152ea33f822b70c0c13c457a14a872f4aa16dd` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `codex/author-approved-mac-workflow-20261127` | `3616c75a8a08dc60eca0669b96f5ec7b0ee19081` | Coordinator triage (owner unverified) | no | Keep unmerged | Keep `refs/heads/codex/author-approved-mac-workflow-20261127` pinned until archived |
| `codex/author-approved-mac-workflow-ready-20261127` | `4c681af165e0cfac66cb02f1193613367f5e65ad` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `codex/author-d3-shared-decision-packet-20261128` | `8cefefaa33042cf97d073a38fde5830fcafe4dbd` | Coordinator triage (owner unverified) | no | Keep unmerged | Keep `refs/heads/codex/author-d3-shared-decision-packet-20261128` pinned until archived |
| `codex/author-screening-deepthought2-ada-e0-20261127` | `070391387b7d2242283e6d63991825f33a2c6fd6` | Coordinator triage (owner unverified) | no | Keep unmerged | Keep `refs/heads/codex/author-screening-deepthought2-ada-e0-20261127` pinned until archived |
| `codex/g5-tails-scope1-sd-20261127` | `d1843cd8fae1bccef201e95fcb86b743a13f12bd` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `codex/layout-flatten-preview` | `20f39a52065af3696f182f23fe530df71c15e08f` | Coordinator triage (owner unverified) | no | Keep referenced/protected pending owner check | Keep `refs/heads/codex/layout-flatten-preview` pinned until archived |
| `codex/paper-b-manuscript-repo-20261127` | `83cc3fe6608985b6788d0c70bd42c9438ffa71a4` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `codex/paperb-plan-results-20261127` | `dc453c2bdafeff5f970ffac7de8d626064d90bd0` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `codex/paperc-theory-20261117` | `33c2a012df087e4662b89ed44154078a1ff92973` | Coordinator triage (owner unverified) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `codex/screening-note-p4-4b-approval-20261127` | `649c5f025e98adfed6d711fcce64e63b66cb999b` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `codex/stage-approvals-20261127` | `e1393e07c86b42d29459afc3024a900d34dfef65` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `compute-20261129-17-p4-check` | `5eedd5eda1c006237c07ee9ca7df60c623a9c116` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-20261129-18-d3a-launch-stop` | `4260d6a59a8eb3e11a2673894e532a7b5934af43` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-20261129-19-eint-shape` | `d8ec123c83bded1aefc86c2ae2c5bfa9f5b749b4` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-20261129-20-d3a-driverfix` | `08ade9bbb96771d4cf11890e02f4d3e0444175ab` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-20261129-20-driverfix-review` | `bf5e977b8fb7a4ec61fe72491e2783ea2760398f` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-20261130-01-eint-cap-check` | `53e426d723cc445e32cdc8244cf557db6c81db86` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/compute-20261130-01-eint-cap-check` pinned until archived |
| `compute-20261130-02-gridka-route` | `c55b1a16cce3e98194d43da9807a820d7565a066` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/compute-20261130-02-gridka-route` pinned until archived |
| `compute-ada-p4-venv-20261127` | `a1d0cf74e103c178503b42009d3b175fff8c94c5` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-ada-p4-venv-review-20261127` | `a2efbb4070d03475f34bf6c7172543b33a2e9165` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g1-adapter-20261127` | `ac01717eead9129c6b5ee46e64e7fd7221d5ed79` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g1-adapter-review-20261127` | `9cd66d19af73a147fe553e26701967cad692a10b` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g1-core-review-20261127` | `381262de5bf5d48ab83c61bf5ddfc57702a4a9e2` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g1-design-r6c-20261127` | `c1832cf62584bcbabf9a176d705c447be6edb676` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g1-design-r6c-review-20261127` | `354f5ed5905cc2585bb1753607d236e4fdc02789` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g1-final-20261127` | `ff244366b7168a210a302b37deda5438f83c9e6e` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g1-final-review-20261127` | `d5acf3ab2cdff98cdd6c0e2760f427ebf88df891` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g1-replicate-20261127` | `478c3348c1e4b253462c2fb5fc9ea2194cbdefe8` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g1-replicate-review-20261127` | `2ba6435ee0407dc846b0b028dd45108d18be385c` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g1-snapshot-20261127` | `44075323d56efc76573590aea4ec7b28567b3490` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g2-constants-20261127` | `79b0a0ce224ba47b9bd7717c093e19d3e09fbb1b` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g2-constants-review-20261127` | `f8f0c2ac93272b827ab49a89f06221c4bbaa7aee` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g6-audit-20261127` | `0716ed8d643aeddd3f60a09a6781bf6bd06068ba` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-g6-audit-review-20261127` | `8899aa4ee95ea8409231372c84b8315109f29511` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-integration-20261127` | `39df5b9256ce69fad96659ab8217d452bd0211bd` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-integration-review-20261127` | `dc76484d8b09565930da9ba335f53c69c4e5e81f` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-d3-launcher-design-20261126` | `459398f2c0d729055c75e7db02e8bb723f980195` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-d3-launchers-review-20261127` | `ead7375aed06518045384176e72e66ae974a9936` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-preflight-20261128` | `db8eb526bf1ccdc99fc26dc47c52539d10593620` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-preflight-recheck-20261128` | `c5e2df4ab1c07431bbfde5d99d5254f831fa16a7` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-d3-preflight-recheck3-20261128` | `36a852955387e14246a6fb260b7c6ddb49f9e454` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-preflight-recheck4-20261128` | `b2fb053987a8585b2ff4aec40c5141d37b5bc507` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-preflight-recheck5-20261128` | `64e3c73b8b62def02cf1dcb11f6b2696a0a09409` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-preflight-recheck6-20261128` | `ce9dfdf906d5d7b9192ac1fbee72a86276c508c4` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-preflight-recheck7-20261128` | `ae1129f6f5f663dd7b856559e364f922c588b8ea` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-smoke-20261127` | `7ecc35947ef95757d146fad36b10d86fdb1c2a8c` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3-smoke-review-20261127` | `936b2c584a661c4cd96538b07a2768321eae5d15` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-ada-20261129` | `d17cb4e390fa3ef65c2af31dbd3689af1884da89` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-ada-p7-review-20261129` | `ac331943db860879022528ea763487d3025e9f0a` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-ada-prod-20261129` | `fd42e42c8360d5b68167354f790ef98c537179d2` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-ada-prod-review-20261129` | `03c6502a715cb603c7a07c8bb989ab29bc38df11` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-p7-20261128` | `3c12db25301e89c1dc86946922bfa840f4d7c254` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-p7-20261128-review` | `b86e89661dcf576534630894fc9c47d65448907b` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-d3a-p7-exact-20261128` | `d0b3b35cb3168539a87f68140f556871a5758dbc` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-p7-exact-20261128-review` | `688028b53184cb8e911faad1027b67c2ef787073` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-p8-host-20261128` | `4fb1fae3b49ca64698eac51369c6a97dbf26611d` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-p8-host-20261128-review` | `5131f204c5d6fb9a2277326523fb293f49879289` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-prod-rev6-20261129` | `fc5804052bc8aa6965bbee2036575f5c81710236` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-prod-rev6-20261129-eng-review` | `c5f684d1681055657ea4abf13ae7754eb02a9b06` | Compute (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `compute-d3a-prod-rev6-20261129-eng-review-r2` | `ec840e76da3c67a2237435b47c7f4cd547e469be` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-prod-rev6-20261129-review` | `6c4bb1ab4b23d6d0c958f308cffe321c38e46562` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/compute-d3a-prod-rev6-20261129-review` pinned until archived |
| `compute-d3a-production-route-20261128` | `6120d0e7b5f26d2cb8a844cb7c557aacd92c9f9d` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-production-route-20261128-review` | `e814b1ab1d9f3c8da42da5ad47cf80101849277f` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-d3a-template-checks-20261128` | `d617fd3299a24938621e5009846be943889fcd46` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-d3a-template-checks-20261128-review` | `6aaac39e28500f133b8b5f90fb8bc22bf426cbb9` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-eint-ada-staging-20261129` | `9c18a9ea62d09726d60664c8258a59db051d7c87` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-eint-dev-census-20261129` | `bf520e8326a5cd82f63830fb87e5b6bd5ecf2892` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-eint-dev-census-review-20261129` | `28f6f52ac722963e4e2a85d7c51df52c2c8b4bb8` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/compute-eint-dev-census-review-20261129` pinned until archived |
| `compute-eint-smoke-20261129` | `bf3a3695492fef21b7050fd554a3df68ea74da5a` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-eint-smoke-review-20261129` | `2548ba9e8af317140589e5064e24a81eea870b55` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-expansion-g1b-20261127` | `50fc9cbc96147ed2dd28ff9826915167810eb292` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-expansion-g1b-review-20261127` | `618ecaf48d24311407d6a72830ed86331053cd38` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-copy-verdict-line-20261127` | `e6d6d50d245445fc1147ba6c47b7976105e10128` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-g5-expansion-isolation-etth1-20261128` | `ea6ab2bc743af7fe15b5678e0fd3983d3e47b90e` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-expansion-isolation-etth1-20261128-review` | `21ccbf648f4d9a29c36402087b8d491b4caf2242` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-expansion-isolation-forestcover-20261128` | `3a334d528d4be799c049d3748b8fec4c8c01f58b` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-expansion-isolation-forestcover-20261128-review` | `eb34c563e36f8f55058d49a0cc1a97edeb7e377a` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-expansion-isolation-metamaze-20261128-review` | `9f930de3266e6e730795b664497fdaeb5ef12a3d` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-expansion-isolation-titanic-20261128` | `af191d0119976aeb2f47762f31ab11003d477e33` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-expansion-isolation-titanic-20261128-review` | `b07ae34db8aeff81dc4ca76ab570710b9013a44c` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-g5-launch-base-20261128` | `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-p11-host-tests-20261127` | `f40e5eef97b36ad4aee7a9389403eee7a080cd3f` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-g5-p11-hosttest-20261127` | `ba5f1e4a2386cb7066ec4908e34a04dde17cab97` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-p11-hosttest-review-20261127` | `f87a17cc17eb77bb97387bd0d16d2e11b10fa241` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-p11-matrix-20261128` | `ba02dc21d1f7ae29264f290b20e762c32835a100` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-p11-matrix-20261128-review` | `e6126a65c7bf5c1dec072ff3146b1fac9f91b002` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-p11-matrix-complete-20261128` | `0ce1e664b9ef836f83c7f147bd24334184d896c5` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-p11-matrix-complete-20261128-review` | `b186d017e179988416aa3af75b0c2fd5106eb0eb` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-p11-matrix-rerun-20261128` | `f963b1bb5f407004510ef9421a5354c258234e46` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g5-p11-refusals-20261128` | `dec84350a5f93957287f5a9f6fb9cc1f5066b3d0` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/compute-g5-p11-refusals-20261128` pinned until archived |
| `compute-g5-p11-refusals-20261128-review` | `be56676c6a4803c9a70d3960132d09bae7d795b1` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-g6-smoke-audit-revert-20261127` | `345f4c97dc9b6f2db2336ba9ceea53726f12cbde` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-g6-smoke-audit-revert-review-20261127` | `6eadf6555d7be5c0b5f640ff3cf38886f592db2b` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-houseprice-cpuset-20261128` | `e1a16d59e298d1fb869f535d04dee60627046fda` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-houseprice-cpuset-20261128-review` | `280d846ed4afed85e6abba878087234746b8f7b5` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-htcondor-cleanup-20261128` | `459d10c03bad77c6057c95011f7d8cc2a3c3c3ad` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-htcondor-read-20261129` | `729a12dc5e0e54af9627fb5e1e33bd54165da26b` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-kit-c1-disposition-20261126` | `0503953f12d366bced3fc8958857249491396056` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-p4-4b-reprobe-20261127` | `a801dc60b1a84a1bde5bc5cb3872183ba709f708` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-p4-4b-reprobe-review-20261127` | `46b6820bdf5bac8ea0a8c72ed23bc4daec144797` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-ada-hostconfig-20261127` | `95ba1f2ab002e2dce81c5b241ab7b010ac50fc33` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-ada-hostconfig-review-20261127` | `f173ede7fc53f9c311a4b0d4a53b2166a56f5b06` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-ada-probe-20261127` | `4e51adefc60b937beef0cb648ec7a800f0f222ce` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-ada-probe-review-20261127` | `609581447c369052af3a9a6873fda1bf3260b7a4` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-e0-fresh-20261128` | `c22ba02108b57bcf5705e1674d0e7dab27bfb1d4` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-e0-fresh-20261128-review` | `0bd80f7acfe1161fd310b594a6727333fa13017f` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-labelfree-20261129` | `f798753a9ed72735386180c0e37e9abb0e9aad1c` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-labelfree-20261129-review` | `404694c5400476142f0f19e7f1a027bb257e9b7d` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-p5-timing-20261128` | `902ef2c67c2d7f487b951fefde6e0dc9e5cfa02f` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-p5-timing-20261128-review` | `8a5316f1004b17300388e7885b1e2f6754d5493e` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-sign-2-20261129` | `ce047b9bc0de5e3ce217b9ccf13f4ccbb2fb2932` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/compute-p4-sign-2-20261129` pinned until archived |
| `compute-p4-sign-2-20261129-review` | `fdc307d2320fcf9a6a26ea40a9efd6cf438cab67` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-sign-20261129` | `e010f362cd7c03e08839f5576db084baf06d254f` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p4-sign-20261129-review` | `d7fa9f8d709bf3c31767ab60189dc77a1bfbd2c0` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p5-ada-smoke-e0-20261127` | `28e451ea12d948c3ca542de2e6747952ed43dd3d` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p5-ada-smoke-e0-review-20261127` | `be396f102d57ec5d418250eee9d82bc93894766a` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-p5-e0-repeat-20261128` | `2cd0bd88a236b7025c32f8301a8309036b42667a` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-p5-e0-repeat-20261128-review` | `ca1c1cf859d9613ccff7afc15bec3edbe311aa15` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p5-smoke-percard-20261128` | `1e8b4aecf31ee4f240e697dc6b3e8f355e78bfd4` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p5-smoke-percard-20261128-review` | `f422df34a411c57f5551a43a852baf11d38d1d14` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p5-tasl7-e0-20261128` | `391c12bc4d654313bdf9d3da652f45fb0f4bee4e` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-p5-tasl7-e0-20261128-review` | `7b1c697e5769275bbcb830d5567d392dc05fba42` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-preflight-blockers-20261127` | `28352976e3218ad864a8892ed1689c1ceb1c24ed` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-preflight-blockers-review-20261127` | `6d0452f5621c4b8578635a0f3a6bb448d075db60` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-rel-t1-g1b-copy-20261126` | `0c1525d488fb43f61155fa93b2fe444d738f530f` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-relcopy-x-20261128` | `c70fed2c6fde7facdd8df5c6c4ac2bd781fa9dbc` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-relcopy-x-20261128-review` | `c257c58f7a6e05cbc9e94741f4b2f5f5d533a521` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-resource-survey-20261126` | `58e6bbebb0f91913c857825be1861cd6a282d17d` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-screen-cache-rebuild-20261127` | `e6aced0f2039d2b0f380fb2a480d82768d1b7e59` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `compute-screen-cache-rebuild-review-20261127` | `ec6c15c57dda9a9bd3b7fd436908f2145c008be7` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-screen-dt-stop-20261128` | `b7cc5f70b626e28c5a4e6d7bdb32e0292e71c6aa` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-screen-dt2-20261128` | `52f43df7d1b10ee76dc64467d773c7765e27eb66` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-screen-dt2-20261128-review` | `69399f09ded8037799018d2a1902c8892a2f2db7` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-screen-measure-reissue-stop-20261127` | `2d7f1e9c065b4cd421a43d02f1e6ba549abf829c` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-screen-measure-stop-20261127` | `30781f0b8a65c0653585dbb897a1fde6d3d072eb` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-screen-smoke-repeat-20261127` | `05f3e115ec6fc0b833d6639f055d07e1246a6bda` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute-screen-smoke-repeat-review-20261127` | `bd26499987d0b51020ff3c4bdf1d7adc99dc888c` | Compute (name inferred) | no | Keep unmerged | Keep `refs/heads/compute-screen-smoke-repeat-review-20261127` pinned until archived |
| `compute-screen-smoke-stop-20261127` | `33767535b39d2962d37ea75164b37f609a7d4b9e` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/compute-screen-smoke-stop-20261127` pinned until archived |
| `compute/20261129-15-p4-fix2-preflight` | `cde7140345d7087f3b5e92d9a40854975b863edb` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute/20261129-15-p4-fix2-review` | `eb553c324cb86f3f99f64b2f8b9ccab0d53b45a8` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `compute/20261129-15-p4-fix2-review-2` | `72512ac535fac7fa78ddebcd536dc039672285fe` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `coord-compute-report-20261129-23` | `27ce309995b18dd05a2f0a9dad8da4a2b60b47fd` | Coordinator (name inferred) | no | Keep checked-out ref | Keep `refs/heads/coord-compute-report-20261129-23` pinned until archived |
| `coord-compute-report-20261129-24` | `c980837172e2f3b184c60210acacf4aa8e7059bd` | Coordinator (name inferred) | no | Keep unmerged | Keep `refs/heads/coord-compute-report-20261129-24` pinned until archived |
| `coord-compute-report-20261129-29` | `1e651c0e12b3139ef47b58b1fddfb5168304d0e9` | Coordinator (name inferred) | no | Keep checked-out ref | Keep `refs/heads/coord-compute-report-20261129-29` pinned until archived |
| `coord-compute-report-20261129-31` | `12aea0242fc27d72382cdddddacffda205bcc3cd` | Coordinator (name inferred) | no | Keep checked-out ref | Keep `refs/heads/coord-compute-report-20261129-31` pinned until archived |
| `coord-compute-report-20261129-33` | `f071448d7848ccc8c70ee7edafb7ace5dd5de799` | Coordinator (name inferred) | no | Keep unmerged | Keep `refs/heads/coord-compute-report-20261129-33` pinned until archived |
| `coord-compute-report-20261129-34` | `781adff8742dd33f4767761802e07413b4d861fb` | Coordinator (name inferred) | no | Keep unmerged | Keep `refs/heads/coord-compute-report-20261129-34` pinned until archived |
| `coord-compute-report-20261129-35` | `b18d4d4ca2791fbee6abb8672aabb49660f72d07` | Coordinator (name inferred) | no | Keep unmerged | Keep `refs/heads/coord-compute-report-20261129-35` pinned until archived |
| `coord-compute-report-20261129-36` | `600a915b2e01e2d7b717fe888db1080aaff6c69d` | Coordinator (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/coord-compute-report-20261129-36` pinned until archived |
| `coord-rev7-publish` | `377ea20fa1d453fb8d80d6ef04c806246dd93840` | Coordinator (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `coord-reviews-20261126` | `5b3379ecac71c39c6fa26524487a99f59e122612` | Coordinator (name inferred) | no | Keep checked-out ref | Keep `refs/heads/coord-reviews-20261126` pinned until archived |
| `coord-row-g5-signature` | `f8294605ec0b7af08cd68d0a296b0c42ca35c149` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `coord-soul-reconcile` | `056a9466c6c64d624c21b7af6ded96768e377fc3` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `coord-xnote-prep-20261126` | `bfbd7af03351d6c94621ff36702860ab57f8982e` | Coordinator (name inferred) | no | Keep checked-out ref | Keep `refs/heads/coord-xnote-prep-20261126` pinned until archived |
| `coord/compute` | `600a915b2e01e2d7b717fe888db1080aaff6c69d` | Compute (role ref) | no | Keep authority/protected | Keep `refs/heads/coord/compute` pinned until archived |
| `coord/coordinator` | `be147623e681f149d49eb8f833965902bc9fe684` | Coordinator (role ref) | no | Keep authority/protected | Keep `refs/heads/coord/coordinator` pinned until archived |
| `coord/local` | `e2b2d8e8efcbb67dffcc732f470716c707002642` | Local (role ref) | no | Keep authority/protected | Keep `refs/heads/coord/local` pinned until archived |
| `coord/writer` | `b54ae08a41c0b95fa6fe24163726c0a51803755a` | Writer (role ref) | no | Keep authority/protected | Keep `refs/heads/coord/writer` pinned until archived |
| `coordinator-rows-fg-20261126` | `52a3ce7a6e37e4b219c794828bbe32b59ede266c` | Coordinator (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `docs-c3b-wdbc-fix-20261121` | `7219a57a952cae55e4cbe69e91704a3a35feb83d` | Coordinator triage (owner unverified) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `docs/runbooks-16nov` | `b3289232ed862207174641b460448e6a136043c3` | Coordinator triage (owner unverified) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `e1-openml-20261116` | `5d73550a7d6622ab9967b1ce64258aa294baee65` | Coordinator triage (owner unverified) | no | Keep referenced/protected pending owner check | Keep `refs/heads/e1-openml-20261116` pinned until archived |
| `exam-x-20261026` | `8a819f75cb301b073b498895524e0618f509a306` | Track X (documented) | yes | Keep authority/protected | Published main ancestry |
| `fix-plan-freeze-20261122` | `f93264fcdf2e20e46c213d2f327dd10a52f37a6a` | Coordinator triage (owner unverified) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `g1b-noise-20261116` | `231b66932c24aef36bce6a712ea62248e75c2e5f` | Compute (documented historical cluster/experiment) | no | Keep checked-out ref | Keep `refs/heads/g1b-noise-20261116` pinned until archived |
| `harness-defaults-check-20261120` | `806ce2842be188a37ca40881ebbf4778ae7c9e69` | Coordinator triage (owner unverified) | no | Keep unmerged | Keep `refs/heads/harness-defaults-check-20261120` pinned until archived |
| `htc-image-v2-20261115` | `cbd0238e3b91ac79f2fba3f381451d8d98ec8103` | Compute (documented historical cluster/experiment) | no | Keep checked-out ref | Keep `refs/heads/htc-image-v2-20261115` pinned until archived |
| `htc-image-v2.1-20261121` | `006fc315f7700130a49ce465cdacda28e85674c5` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `htc-image-v2.2-20261124` | `667bb9c2f2d8948a5c6e981adaf54c668a39a9a9` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `htcondor-container-20261115` | `43e53c81cc68c5eb5053cd1db05fb14bffc48949` | Compute (documented historical cluster/experiment) | no | Keep checked-out ref | Keep `refs/heads/htcondor-container-20261115` pinned until archived |
| `i2-disk-20261123` | `10ae0a238085367ddb3a6a1c3907170b23f4a365` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `i2-mem-smoke-20261123` | `e4678334e1b5e93f7d5fcca2679033f529e9558b` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `i2-memory-diag-20261123` | `0dba5dd64638e4a5e2e9e3a7b12e2205f9429e4c` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `i3-h200-20261119` | `fa838c270e12381bf815898039f0214e751e0512` | Coordinator triage (owner unverified) | no | Keep unmerged | Keep `refs/heads/i3-h200-20261119` pinned until archived |
| `int-sweep2-20261118` | `efc55ed861d60f7c984a12a24355f3726b0d3631` | Coordinator triage (owner unverified) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `int-sweep2-c5-20261119` | `dd1e22be81fd52091b7d94d166804625d662838c` | Coordinator triage (owner unverified) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261128-02-p11-smoke` | `b9e195acf3b0494410cbc752568ea920ef1623d6` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-03-expansion-p10` | `8962135cdd2d64eedfad936391da94a5919f354d` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-04-d3-step8` | `ad6e5f18faeca24f4e82b9bacc85cfbfb1bd2e5b` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-05-addenda-p10` | `4299fd66174429f11cf7f1937db5e78434fa3be4` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-06-d3a-readiness` | `d0ab8b57f5a934f051f38514d63673ca628c66f3` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-07-d3-evidence-accounting` | `bb3f2e8e388322dbe4ceaa786a13889255c51baa` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-08-d3a-note-fill` | `feb3c132526e3614b13ec0c6a629ae1c4038d961` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-09-d3-rev5` | `460bc5b075854cc2c9bd2a807fa501d160837f15` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-10-g5-final-render` | `6466e0440e7ee8ff292e148c1212b5742685629d` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261128-11-g5-spec-test-fixtures` | `cdcaeaf075f781946426c1a92f0cad9eea0660f4` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-12-d3-step8-rev5` | `b7cab83a45125296682315c20dc97030de7e1d0f` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-13-p4-phase1-note` | `ef11f990aca966808a632237631bdc13b9aa5d8f` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/local-20261128-13-p4-phase1-note` pinned until archived |
| `local-20261128-14-g5-addendum-etth1` | `5e924f81f41beb34dc5ad30ccceedf35620ca474` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-14-g5-addendum-metamaze` | `9798799c973ec4dca107bf45fbd2882a97b6d921` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-14-g5-addendum-titanic` | `6e2333e930b1cf5a3139d132bf81e61aefb9fc51` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-14-g5-etth1-addendum-review` | `f352248a6716e8f555cf1ebdeca4bbeffc12df9c` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-14-g5-harness-isolation-qa` | `72e8ff393f36791c5fdb1070007fe4c86bfa3f40` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-14-g5-titanic-metamaze-launch-review` | `c7788764718219b19135dcb2365d4355535dc945` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-15-g5-etth1-launch-base-review` | `0312b5832f55fb6c808705fcf611e364f5b1a54b` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-15-g5-launch-base-etth1` | `e9441f03128bf6ed7291b854e70773f4c1dd5fba` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261128-15-g5-launch-base-metamaze` | `4ee43037c06efc7398bf4b698489c0648ae3eb0d` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261128-15-g5-launch-base-review` | `a0677aee4ee1c5151e1fd95e84bcfa734bc108b5` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-15-g5-launch-base-titanic` | `88edb84f3c252fc75b760f2650170a14462379f0` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261128-16-g5-addendum-forestcover` | `9825ee84a9eb28e20be076a4caffbd4f9d1dbb40` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-16-g5-forestcover-addendum-review` | `8507f061d2e5d5cee011a23357ffa48802d1cbed` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-17-g5-forestcover-launch-base-review` | `800c8ad6748dc6db4dccc095ccb6aec1fdd15ef7` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-17-g5-launch-base-forestcover` | `f96069d0df2633a35402dd5dc85abf1f8885a6b3` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261128-18-d3-predecl-rev6` | `d6f0726d0ef81d471a062efd5c203a6949c2659a` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-19-p4-phase1-p3-fill` | `36bb9834ccb87f2641d425300fd990a594b0274c` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-20-design-edits` | `fc8c8db3cab763c5a60f6e27b18d63caf5e76bdd` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261128-21-d3-step8-rev6` | `dfd3a63414796488ed5a4057b4602200169ab2ab` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261128-p11-host-repair` | `2f110e269819ed20e85fe6566d1fedc3367ba7ed` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `local-20261129-01-eint-census-spec` | `0321718efde52a80da6d483f22d8599fdc552f9c` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-02-p4-guard-fix` | `382f0df6bf4bbca2a98815eaf5974839483eac9b` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-03a-compute-harness` | `0fe3d9f0ff8fc9097092aeea332d9468705b05c7` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-03b-d3-report` | `1520be3ffac3bb23135fd8c2d3a211009fff6335` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-05-eint-reporting` | `92abd925c95911653f329a67bc7f713e73604a46` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-06-verification-value` | `6d2e03c8588d759f2d9037f6fd93dac0ffb6790a` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-07-engineering-replay` | `392472f4ed289d7056c74459e986d1bf8d8acbc3` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-08-p4-note` | `7512188d6987f9c4fd45a3491a67a0e3945bb777` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-08-p4-repin` | `ddd60759e45ad1e04d935e5a4479dcf7a53dd992` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/local-20261129-08-p4-repin` pinned until archived |
| `local-20261129-09-d3-rev7` | `70369aeb469d062bfa8cd60f241fab8fab00c384` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-10-eint-dev-binding` | `182eaafbfa15069e059e701f5bf6aa52e65a818c` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/local-20261129-10-eint-dev-binding` pinned until archived |
| `local-20261129-11-eint-dev-guard` | `541e339aec62bf7690ca9a8a5cf1047699dbdb1e` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-12-p4-guard-fix-2` | `878044948bab9032b446227e7a6f1d8e34965cc2` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-13-d3-step8-rev7` | `8841d87ff1524300543ffe3dad1828afd47e61ae` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-14-d3a-launch-binding` | `4b833b9c6a5994a968d09a33b645c29f0c871f81` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-15-p4-note` | `c88235ffb10cae28c7d6b74cc3eae57dc885e78a` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-15-p4-repin` | `75887b3fc2e0bac301a766b83f46f147ac8bae2e` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/local-20261129-15-p4-repin` pinned until archived |
| `local-20261129-16-eint-design-check` | `6288f991c5049a1070875095cedeb072b97c1b18` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-17-esyn-verification-study` | `521437955e2c9e92dff2a0dee95206d250a60ad2` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261129-18-eint-next-sheet` | `864cf3824ff7ce5b7103e271da54de7db338466e` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261130-01-paperc-cpu-notes` | `0bc5a3a6f3efd4f3cfef35e514febd34236d06a6` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `local-20261130-02-post-g5-readiness` | `4f494ef8fe535a1f00715d29a51bc1be2747e681` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/local-20261130-02-post-g5-readiness` pinned until archived |
| `local-20261130-03-d3b-note` | `619a9d7e830ca4085ef771fe48923a82dc7433ae` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/local-20261130-03-d3b-note` pinned until archived |
| `local-20261130-04-d3c-predeclaration` | `7391ffc5612d878cfa90cadc96785c84cf5dc7ad` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/local-20261130-04-d3c-predeclaration` pinned until archived |
| `local-20261130-05-p4-phase2-a5` | `7b926a32a322f6093212724cc7f7c2f235a97142` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/local-20261130-05-p4-phase2-a5` pinned until archived |
| `local-20261130-09-paperc-b-spec` | `9329d86014b246a0d0a67b7f0838e9bcd794e5c4` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/local-20261130-09-paperc-b-spec` pinned until archived |
| `local-edits-20261128` | `c6b1191628cc1f0efbf2762e2a024a9630c1f59a` | Local (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/local-edits-20261128` pinned until archived |
| `local-edits-20261129` | `9e8bce12fc136f45574bcf6397b65b750b9709e9` | Local (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/local-edits-20261129` pinned until archived |
| `mac-a5-t1-prompt-20261123` | `9a5dcff6dac8a4d5ea015ea2bb5809d90f6a09c9` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-ar-u2-text-20261121` | `245fba8f45a8f4ffd1ec5665f5fefb2a1fa44069` | Local (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/mac-ar-u2-text-20261121` pinned until archived |
| `mac-b1-20261107` | `78afa073d8a9d840d63eca081082b923cc6e5ab5` | Compute (historical experiment) (documented) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-controls-pos-20261123` | `70af1457bb9fa8c7a40e0c646f83d52cfac362d8` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-cpuset-repeats-20261126` | `5f1aead043fd2dba7a82403b61bfa798b113b528` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-d3-a0r-20261127` | `f81739c8fe171997e65da240a936a4cde4cec8eb` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-design-20261126` | `4f4634c48bd70b2dd60ee815a5d9819b41fa04f0` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-egate-20261127` | `871d4712fb5611ef4dc1de466f0b6d49b17837d5` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-fixr3-20261127` | `2d4e9cf250f2e3861cc8ba8b8ff12ec57ad12c34` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-g2-constants-20261127` | `6cf882b0244429e3e4835095780d522d2a6c246c` | Local (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `mac-d3-g7-outcome-table-20261127` | `e33abaefbbf7ee11dc623c61e1b8fbdbc939fc84` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-g8-accounting-20261127` | `e775b38cd36640557248a08c0dc64da3f0ddda5a` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-g9-sidecar-20261127` | `27564dbbcf998f30fe1411081e52cadc2f26c157` | Local (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `mac-d3-gate-output-20261127` | `796c43a44c9c5c18f13dd1a402558f51c71e2482` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-hpo-ref-20261127` | `666320c95fa13c78e8c95054f86c03fd4ef98b3b` | Local (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `mac-d3-hpo-ref-resume-20261127` | `b57131b5fca9b428989dc2a804a8a7a9f5d20f15` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-ladder-20261127` | `222de37adcaef3bed0ebc47c7e62cedb2bc8d9bc` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-predecl-20261122` | `a24a55bfb9e15cd46870819b6c9c8cad69c2974a` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-d3-predecl-r4-20261127` | `6412b8436fc80e6faf5943f783b9cdaa32f62fb4` | Local (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `mac-d3-r4-binding-prep-20261127` | `ba7d69df804c91d6e55948d4b8f63eedb996fed2` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-r4-g2-binding-20261127` | `47e0efc69755fc81f441f91de995f0dcbc49f476` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-r4-step5-20261127` | `9aeebd6ae8c5e0a7ce9f82fa65dc8ce5606116f8` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-r4-step5-repeat-20261127` | `9841e2c0bf3f04460915016327c90c859376ac95` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-r4-step5-third-20261127` | `0c691ce8fea74f0d86361d40c0c11315f0103aee` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-d3-verify-namespaces-20261127` | `e44d966f201d15aa627d5399ca2fe7ada0e15958` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-d3c-memo-20261127` | `aacde378489729f9db897df8694384b1bc7421e6` | Local (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `mac-d7-diff-b-20261124` | `c2804f58cd5e9f9dcdf981e728ea30bbe00d6bbe` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-e2-code-20261117` | `7ea3ca88952cd16957171df1efa10101a1571674` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-fold-20261121` | `d17d89304a94285fa612c9c89be8d9549454180f` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-g1b-ar-20261122` | `3bd9c90ed560c2b7f0d832b54c7b05f4ab7eaa71` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g1b-auth-20261121` | `c3e83fda2923ddbda8d38d31f926e03ed629f8b2` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-g1b-expansion-20261126c` | `b335fdf0d73466bb2318205f203f0ad323f017a4` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-g1b-h200-20261120` | `c894d0f6a7aa2e153091d63ce6ce9af37c501b32` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g1b-xc-20261121` | `9f678efd0328fb67335554f1fac92ec4389c25a2` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-g4-auth-20261121` | `348e2bc8e2ec4e62924e29bf9ef101f00507ab61` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-g4b-repilot-20261124` | `f55b8a1e9ab959e3b88f57d742f198dacae7fd6a` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-g5-audit-hosts-20261127` | `497884d5f42c6941e32a9d7d5458577a1a4a5c5e` | Local (name inferred) | no | Keep checked-out ref | Keep `refs/heads/mac-g5-audit-hosts-20261127` pinned until archived |
| `mac-g5-code-20261123` | `da6cd859a1f70ea937953fd9cb6fc2ec57902b9b` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-code-3b-20261123` | `926ad83b511d23b46241bfe6befdb44f9b687d03` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-code-3b2-20261123` | `459b2161d404d7ca37c729806962d1e0160ca1f1` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-code-main-20261123` | `deb888ccd1b1c895e03ed1967a470b9f8da1160c` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-draft-rev9-20261123` | `3ad275e91fb21895dec3a878a172fdd099ca06b2` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-expansion-addenda-20261127` | `cc4da5b2ebdddd48168684840699869b5af32cb4` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-expansion-addendum-prep-20261127` | `4fe8ac1f11b7667fdd02ee3d29e4d89545de6eed` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-expansion-binding-20261127` | `93915feca1baafa444eeb49585de093085a0a66d` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-expansion-relcopy-20261128` | `e1e1a30903e64db7d22d945578d544766f861ea6` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-followups-20261123` | `eb344c486024d5722a5d398d1a5621005f8929da` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-pilot-basis-g4b-20261126` | `079393decba21d0d0dc8961771ff11a2da80f9f6` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-presplit-publication-prep-20261127` | `486d1150bfa41d29f5f065d9eed4cbf53272f7ac` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-render-20261126` | `2959b3694c0c6680dae80f84f79a2aa3989667ad` | Local (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/mac-g5-render-20261126` pinned until archived |
| `mac-g5-s9-split-v2-20261127` | `f5e3827b22d6e14651e2bc038e442669b52203ef` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-scope-twocards-20261125` | `ecd1fba946d1dde62adeb5127efc0640e2e028af` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-sd-assembly-20261127` | `82a22977cf98e01783ba00e2b93ec2e74779f6e8` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-g5-sd-render-20261127` | `bc968b3e945f2cd9c0db3056145facceaae0dc58` | Local (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/mac-g5-sd-render-20261127` pinned until archived |
| `mac-g5-student-t-20261127` | `b9bc00fc75d77d9609d2dd4473a5ca7dd0b98185` | Local (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `mac-g5-tails-consumers-20261127` | `681f15d71581a086f10859633bcb152aceaeaaac` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/mac-g5-tails-consumers-20261127` pinned until archived |
| `mac-g5-tasl-rev8-20261122` | `d802195d0e736898e47416bbcb0bd49ad2f68489` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-gate-v31-20261121` | `302c95e185f9f4ce6f25c1903b643887cb18ab5a` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-harness-isolation-report-20261117` | `6655214e399c6548c71e680c50f457e956be6f63` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-houseprice-cpuset-count-20261127` | `b5626bf4aa5486395714e30186263ad6cd896af5` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-hygiene-inventory-20261127` | `2005d0b0cd3f676eff5649213b0110484b4a7743` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-int-trial-20261114` | `5d8c0274ccd4b557d25e0dbee58e0bf565059173` | Local (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/mac-int-trial-20261114` pinned until archived |
| `mac-m3-dryrun-path-20261114` | `129317d1f3a7505bedbb6285401a148189ef531a` | Compute (historical experiment) (documented) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-manuscript-20261122` | `1f89cb48b4be609f413bac595c55b1b75c7e5ac4` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-p3-split-20261121` | `2f5f4093667395a52d6bd79ce5b5411a7bbf38af` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-p4-4b-checkpointing-20261127` | `585ed0d04bebfe1d6235d69b4bfe18207250ac39` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-p4-ada-venv-20261127` | `4a77a45ba0740d0d2ce7285b9bc6890ccb1d0248` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-p4-direct-20261126` | `5d1e2833652f1e19f178f8b3b262ca7ba4034491` | Local (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `mac-p4-p2-disposition-20261127` | `0798e8697384d7f3343df91a17bbdfc137bd51ae` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-p4-p3-ada-draft-20261127` | `82940a4988775eba6c8ed2d89de88f220af2e25f` | Local (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/mac-p4-p3-ada-draft-20261127` pinned until archived |
| `mac-p4-p3-runner-20261127` | `8c8b9fecf3c2d478ae4a2c6e9731565f349649cb` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-p4-phase1-ada-note-20261127` | `68ed7514609d4d88f4b52b5ddb59a515a2d8dac5` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-p4-runs-stop-20261127` | `85c54419384407f410013e558158332c3ecbaa0f` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-paperc-consolidated-20261127` | `2d0df77a21861bb3f6b7d59c89751670eb4cb5d6` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-paperc-eint-census-prep-20261127` | `a9057712d9096971d1ef67f771a4f1f98b7de895` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-paperc-guarded-first-accept-20261127` | `008895a4ba08471e20ebfb3b125d1d516e5f17c0` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-paperc-rl-20261121` | `24ac2e3f13443b5eedc6167ddf1905bf8814265d` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-paperc-sweep1-incumbent-audits-20261127` | `a193ffc25ed6e54222e973f4f8903c2f3605c9e3` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-postfreeze-reads-20261123` | `a8cf7882840aed1b11fb3dbfaccaccc9f70b17c8` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-postfreeze-reads-signready-20261123` | `7cf39c74a7c8af6881dc2cc3187abd4c173e2f48` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-postfreeze-units12-20261123` | `09715caac662d891bdaf517945214c75d5fbd5f6` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-proofcheck-ai-20261123` | `79f6442f197d4000acbf2ab12a362a8089f537df` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-proofcheck-appendix-20261123` | `34131ea35917740331f5d9f9aed43fe674afce89` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-proofpackets-20261122` | `cadbad7de5b1fddc94b5371365ed263bf46978bb` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-release-20261121` | `a9d8ff5e6964ae25730b266d854927d85dc99c94` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-rows-g-inventory-20261127` | `c2c04079d13e3259a1cfe4b97f96d811644fcf3e` | Local (name inferred) | no | Keep unmerged | Keep `refs/heads/mac-rows-g-inventory-20261127` pinned until archived |
| `mac-s2-audit-20261121` | `84725b818357d8a87a23215bb1e5077026528d87` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-s2-d4b-20261122` | `8d83ebb6e5098a0db3f0db9822b2b10c77ca913f` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-s2-m1-v6-20261117` | `566d5646383dc9809d0d903a40d1f62ef5cb57bf` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-s9-sheet-20261127` | `016742b1bd9831dff5318526c8dc4da8bc94f458` | Local (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/mac-s9-sheet-20261127` pinned until archived |
| `mac-screen-arff-content-20261127` | `cb684870f939eec3a32b499a11a6bcce44d4dd57` | Local (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `mac-screen-cache-layout-20261127` | `e9d7f230016ee32a1a338e83af4c01dfd467aeb2` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-screen-deepthought2-20261127` | `123d8bbeb1e8a57a906e59be4d82e98fda73300e` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-screen-measure-20261123` | `bcb32d09e7d9fc7787e7286df75405a29e9f71d6` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-screen-measure-fix-20261126` | `d1f239ee5e1faf78d29d2da8a87e7e844fcc6ef0` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-screen-note-for-signature-20261127` | `b2360a7a54591aee99b8811fa9db7aa039ffacdd` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-screen-note-reissue-2-20261127` | `78dfbada39584927b08767a52a96dedef3542ed3` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-screen-note-reissue-20261127` | `2c471ef83a61a04e2264ba61badfabae67b070be` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-screening-test-20261122` | `e7392a61494f50624712889e745029e0063be5d9` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-sweep1-freeze-record-20261124` | `c5496ece5b089f32475cbfa1fbf0cbbe6cbc45fc` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-sweep1-release-compat-20261123` | `fbbac887f5e5c866fa2f02e1ca98c70549694236` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-sweep2-b2-draft-20261117` | `e9e77f2306ea95983e045d2ffc55e2ddc542f2ee` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-sweep2-prereg-20261121` | `15b7389efb23136c58a86b03e4a95b6e6f180572` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-t0-arms-readiness-20261123` | `4e4d6d1a22be4d0ead26b67e6699ea7c58c15b44` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-t1-feat-decisions-20261123` | `3c1f4b30dfa8ad45369f6dd67c212a24649b7d88` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-t1-features-20261123` | `030b80a0387f8119f96c1f31a4d260e31c6cc0e3` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-t1-release-rows-20261123` | `fb0a51160e2d3fdc72d6e380da19f9dfc835e91b` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-t1-rows-20261121` | `0f3357454971b5c715218c6698404f8297833a15` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-t1-stale-texts-20261124` | `3e4292750fc9ba6a543313804dbfa43029962ef9` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-t1-tasl-20261121` | `7060f90db2f47863132d06e7198b99dbe30dca8f` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-t5-shared-20261122` | `440a3dd904d5a90a11e152aa003dee310f4508eb` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-tasl-chain-20261122` | `570ae410136c2e6f6e14fd20201c58277fbe9ae0` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-tasl-chain-ar-20261122` | `298f27bd2cf91741c8e15c54e91598f229a35453` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-test-only-20261127` | `ab0b3dd938984da52474a79a684c03f78efdb782` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-theory-rho-20261122` | `cdec7b0e81ac3a247ed71f48232cc455926bbb47` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-trackg-port-isolation-20261117` | `498c3b866ae3dee7ebb3b291dfbe1c50249ccd16` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackg-u3-ar-20261117b` | `fca9a1182eadc6ae5d1b9f0090629f8b045e4aa9` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackg-u3-mlab-20261117b` | `82e6dac943a1daf60908320445d09453dd1f3720` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackg-u3-mlgym-20261117b` | `c757f28841d5d8f050e16e01107660a93ec19895` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackp-p3-20261121` | `d988aae4e3a9dc99920a22b5affeb78ad219b098` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-trackp-p4-20261120` | `06673f50b60c12d6007f1581eb365e2cc0db8e1e` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackp-p4-f2-probe-20261125` | `8fa4e7cfb763be9d7a02cce12ddc501f98aa64b0` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-trackp-p4-h200-20261121` | `3eeccf9ad9eae6ded0a3f989f06cfa49fa1f29ea` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackp-p4-p1-20261121` | `fe6aeccc0907fc14052532c4037b91c7fe0182bb` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackp-p4-runner-20261122` | `bb1a9eb006c523aa0ac604e34d672576f0a16142` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `mac-trackp-p4-t1charge-20261126` | `730882b6a8615569739330208c0e1d3844018d33` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackp-p4-testplan-20261124` | `0f7d14c2ee757d006638637cbcaa1c564491a8fd` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackp-per-card-lease-20261127` | `801b2d49432c68f46b3658b1cb27a0d5e99ef9ad` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackp-sft-dev-20261117` | `e0751fbd94028f5225e13de10ab496bcd01cddc0` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-trackp-sft-dup-20261117` | `3923d19c497c254e46b37af28930a85b1a81731e` | Local (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `mac-tracks-stop4-end-20261115` | `795e518b92f4701c2bc221285b3c21fbb742ead8` | Track S (documented) | no | Keep referenced/protected pending owner check | Keep `refs/heads/mac-tracks-stop4-end-20261115` pinned until archived |
| `mac-xc3-short-crosscheck-20261125c` | `010b2201d74d3008c2f3bd232d0ebbfab48049e2` | Local (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `main` | `7bfa1c902d9a6054e45117faa1e98e24a88551ed` | Coordinator (documented) | yes | Keep authority/protected | Published main ancestry |
| `main-t1-ar-pin-binding-20261122` | `ebb8624863556e084c3d4805b109a36cc91626b3` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `main-t1-expansion-hostcheck-20261126` | `2cc9b4fcca14ae417c67bbf742638ae68927342a` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `main-t1-g1b-seven-assembly-20261125` | `01523e032f26a523207621b1c996922afde4141d` | Coordinator (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `main-t1-g4b-pilot-20261125` | `7115e530a5c8073ab4a93c1bb2f18bf89b8b178a` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `main-t1-g5-prep-20261126` | `17d8ca47fec7f9f4a0339735c9bf87aed7c6e7e1` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `main-t1-g5-smoke-20261124` | `d83819244a60e2144209c027191bd4e8afd4d75d` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `main-t1-host-reports-20261121` | `f86980eb71be851f9b4d6788776a620a13e34199` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `main-t1-node-expansion-20261125` | `11a8ed473823be4c266d239a4f321d67a6aa77b5` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `main-t1-tasl-results-20261125` | `d73505bde9cf2f53cd7eca628264077f45e270d8` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `main-t1-tasl2-cpu-stability-20261126` | `dcf7e8b9932a6c48e7f22472ae46329cd6ae3b8b` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `main-t1-tasl7-cpu-stability-20261126` | `b84a2c80cde16028cf48348f0c5537b0314311f3` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `main-t1-xc2-preassembly-20261125` | `ab4028ca5c164b4a862f19c61d8fda4b9c0f67e3` | Coordinator (name inferred) | no | Keep checked-out ref | Keep `refs/heads/main-t1-xc2-preassembly-20261125` pinned until archived |
| `main-t1-xc2-verdicts-20261122` | `8c326a0631343d02406ab08d17bac6bd2b3102eb` | Coordinator (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `ops-arms-a3-20261123` | `340d288c08c1d203c3d08cee51803af2293a67cd` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `ops-b2-audit-20261119` | `b41af8e9354f6c8514e9731ce267a4fab45ec088` | Compute (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `ops-b2-exec-20261115` | `d301ef2ff9eaaffc47be66ace3dccd4132659861` | Compute (documented historical cluster/experiment) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `ops-b2-sweep1-20261118` | `a39fbf83074ce66e0f76a51f58f3e2361712afe8` | Compute (name inferred) | no | Keep unmerged | Keep `refs/heads/ops-b2-sweep1-20261118` pinned until archived |
| `ops-e1-replay-20261116` | `fc7d8e4e30715ca1102cdeeb7574bea4048af121` | Compute (documented historical cluster/experiment) | no | Keep referenced/protected pending owner check | Keep `refs/heads/ops-e1-replay-20261116` pinned until archived |
| `ops-e1-replay-amend-20261117` | `52992b22b50e496935136b50c5b31a79a17d7f20` | Compute (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `ops-s2-audit-20261122` | `4a5f9690c853c230b642b08a26b61bc227950312` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `ops-s2-audit-stop-20261122` | `2829017225bda8c748f52ff028db8e80eddfa37a` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/ops-s2-audit-stop-20261122` pinned until archived |
| `ops-s2c3b-launch-stop-20261120` | `0e635c9ff215c7243b4455e090114e09b354629e` | Compute (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/ops-s2c3b-launch-stop-20261120` pinned until archived |
| `ops-sweep2-launch-20261121` | `c9b5e570ccd26e880cd9958ef08d613ae8c5fb4a` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/ops-sweep2-launch-20261121` pinned until archived |
| `ops-sweep2-report-20261121` | `e47f3f3364bff16f505399bc5f83297b61d3c540` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `ops-sweep2-rte-diag-20261121` | `cab74ccd5c1b0a7dc5904e0b9b4b1b34a7038836` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `ops-t1-ar-pin-20261122` | `9090650ba92dbc2da254d7a793845d00fbad7ea8` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/ops-t1-ar-pin-20261122` pinned until archived |
| `ops-t1-data-manifest-20261122` | `ac298f252ae597d20c8bbb94531439d0a45d05aa` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/ops-t1-data-manifest-20261122` pinned until archived |
| `ops-t1-h200-isolation-20261121` | `9c93d041ae9e297bef3a29a0b7cd7d9441e8585c` | Compute (name inferred) | no | Keep checked-out ref | Keep `refs/heads/ops-t1-h200-isolation-20261121` pinned until archived |
| `ops-tasl-20261116` | `9253192f276f42a271baa2d989691a9a724b2f17` | Compute (historical experiment) (documented) | no | Keep checked-out ref | Keep `refs/heads/ops-tasl-20261116` pinned until archived |
| `p4-hostconfig-fill-20261126` | `021c4eec198ee31e5c150cd49de4fd72a46eba08` | Track P (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `p4-phase1-signed-2-20261129` | `8e72197097dca66e2749ca7e597aa9c53f837945` | Track P (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `p4-phase1-signed-20261128` | `fcfd63f3f6e57c64c7f9c5a233a937dbfbbf6576` | Track P (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `p4-phase1-signed-20261129` | `eda949ed2dae3049458da2820a4020971ea2c189` | Track P (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `p4-signing-key-20261128` | `d4a4793c3c303ce15704ba49f98857552893a46f` | Track P (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `p4-staging-20261125` | `3bbf2f52ba67e69dd10549fac1ab3287eeb4da4a` | Track P (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/p4-staging-20261125` pinned until archived |
| `paperc-build-20261115` | `cf045c39be50de21c23c47671aada44c6c1e4fd5` | Paper C (documented) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `paperc-esyn-scaling-20261122` | `f8176760f286d78c2575b8972158276093f9a6a0` | Paper C (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `paperc-plan-amend-20261119` | `461ecae9d2599e0e5a7a87b34f6fae6496375669` | Paper C (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `paperc-scaffold-20261115` | `b963170e36e1ba1b40527b9d99c11e37cd9bd24b` | Paper C (documented) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `prompts-20261118` | `e7e028cebbff233802342589c3abbc160fbdaadf` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `prompts-20261120` | `6661e05c885c5ec38464a094d5bdade7191b5575` | Coordinator triage (owner unverified) | no | Keep unmerged | Keep `refs/heads/prompts-20261120` pinned until archived |
| `r1-e1-openml-amend-20261117` | `bbcfc4a9d337717c6f03ca6e8929fbbbb929cf3d` | Coordinator triage (owner unverified) | no | Keep referenced/protected pending owner check | Keep `refs/heads/r1-e1-openml-amend-20261117` pinned until archived |
| `rel-sweep1-compat-20261122` | `0aaa171691dd4a1ac7921785a8c921739c5ad0fc` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `release-sweep1-20261123` | `fbbf981d114c4ce07c2d49456670f054cbb11484` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `release-traindev-20261122` | `72373e0c422d4e49e6988219c5fb46c2099aeeda` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `repo-cleanup-20261116` | `9a74bf193bacca30ea2b7568fcf14fd64b1294c4` | Coordinator (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `s2-audit-addendum-20261122` | `421dcfeda28f00760614b9afa01540a83f4f3676` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `s2-rte-admit-20261121` | `093fb6d1ee9845fddb427c98ffc32d46046f3584` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `s2c3-deploy-20261116` | `2b454c3341418d16f78cc81180fa3ab34e67fb67` | Compute (documented historical cluster/experiment) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `s2c3-driver-20261116` | `c545852c7083559a0eccdf7da86ad34ecdc8070a` | Compute (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `s2c3-driver-fix-20261116` | `1e3b032025fc80919aa83e31308113fe3184cf31` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `s2c3b-fix-20261116` | `f77612d18ce09d11d0f5515e1e7526132ead74b9` | Compute (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `s2c3b-live-20261116` | `21b9f70d4bcb06647326a9fc5ca1c141cdc8ef04` | Compute (documented historical cluster/experiment) | yes | Keep checked-out ref | Published main ancestry |
| `s2c3b-wdbc-exception-20261120` | `a234a6cb82656bb30bf9d6d02e1a338b76ca58cd` | Compute (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `s2c5-switch-20261116` | `ee2c2b5d4d14743dd36507e2d80d15a7a6ef8fec` | Coordinator triage (owner unverified) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `screen-measure-prep-20261126` | `01e50defdb28f94ee47334f566fc6dc7a5c8344f` | Coordinator triage (owner unverified) | no | Keep checked-out ref | Keep `refs/heads/screen-measure-prep-20261126` pinned until archived |
| `smeas-smoke-result-20261123` | `48b2ae7054d99fe876c3937bedcccf64b68d6c31` | Coordinator triage (owner unverified) | no | Keep unmerged | Keep `refs/heads/smeas-smoke-result-20261123` pinned until archived |
| `sweep1-diag-20261122` | `a11b552d6b4e7bc4f26e6146f96f39990c9cf3b8` | Coordinator triage (owner unverified) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `sweep2-auth-20261119` | `df58bcd5bdeeb7d1cb1cd1c3beddc29376b3575e` | Coordinator triage (owner unverified) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `sweep2-auth-20261120b` | `149a7b729baff4469e652842d71d1e78ef571881` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
| `sweep2-cluster-20261116` | `acae9fde06b0fb95ba0feffaea067da4fa3ac5de` | Compute (documented historical cluster/experiment) | no | Keep checked-out ref | Keep `refs/heads/sweep2-cluster-20261116` pinned until archived |
| `sweep2-main-20261116` | `d9ff78136e8b7462fe4b6014c99539e44a967369` | Compute (documented historical cluster/experiment) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `trackp-20261026` | `b9ad6f8fe2e771732100f704accd7f2ce7cf20f0` | Track P (name inferred) | no | Keep referenced/protected pending owner check | Keep `refs/heads/trackp-20261026` pinned until archived |
| `trackp-h200-20261118` | `c33aa647c105dcbf73489a2bab03d3d0b395b48b` | Track P (name inferred) | no | Keep checked-out ref | Keep `refs/heads/trackp-h200-20261118` pinned until archived |
| `trackp-h200-clean-20261121` | `443855d540a3c23490e948332fb2cb034ee4355a` | Track P (name inferred) | no | Keep unmerged | Keep `refs/heads/trackp-h200-clean-20261121` pinned until archived |
| `trackp-p3a-code-20261116` | `8662e35991659f7a661fb7ed6be4980791d302f3` | Track P (name inferred) | no | Keep checked-out ref | Keep `refs/heads/trackp-p3a-code-20261116` pinned until archived |
| `trackp-p3a-d2-20261119` | `8309b69e81837fb9719fa01b28f0dde94975e4f9` | Track P (name inferred) | no | Keep unmerged | Keep `refs/heads/trackp-p3a-d2-20261119` pinned until archived |
| `trackp-p4-cluster-20261125` | `8a9d48a1f3c950abb5f2a20b56b59790cb8e3d01` | Track P (name inferred) | no | Keep checked-out ref | Keep `refs/heads/trackp-p4-cluster-20261125` pinned until archived |
| `trackp-v22-image-20261124` | `a20bd02e482bcfea9c8567e65b93c742c28eafd5` | Track P (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `trackp-v22-stop-20261123` | `91617ab4d6c7ace37dab00c593263e187ffda8d8` | Track P (name inferred) | yes | Retirement candidate; owner/author check | Published main ancestry |
| `w2-3-rebuild-unit-20261115` | `2989f3836e53ef055a55ae572eacb108c6bce802` | Compute (documented historical cluster/experiment) | no | Keep checked-out ref | Keep `refs/heads/w2-3-rebuild-unit-20261115` pinned until archived |
| `writer-20261126-01-manuscript-restructure` | `e360d425752334c56cfaba8ff9499315ca15ea8e` | Writer (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `writer-20261126-03-claim-table-sheet` | `acf7d37be0cdddc29f157c311b337807f9cbea0a` | Writer (name inferred) | yes | Keep checked-out ref | Published main ancestry |
| `writer-20261127-01-sources-and-27nov-rows` | `e8dc1e36a09b61e9410132f23551064f1661e769` | Writer (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `writer-20261127-02-codex-manuscript-edits` | `e3af70a495816c3d107f013b9ee2c17593600bae` | Writer (name inferred) | yes | Keep referenced/protected pending owner check | Published main ancestry |
| `writer-20261129-01-audit-motivation-yw` | `83ac45100a7d3932f90e66cf12490d7c9dee2622` | Writer (name inferred) | no | Keep unmerged | Keep `refs/heads/writer-20261129-01-audit-motivation-yw` pinned until archived |
| `xc3-short-verdicts-20261126` | `ded282c800b59e8df8a89f9c8db8c30a0fe6f8b8` | Coordinator triage (owner unverified) | yes | Keep pending owner identification | Published main ancestry |
