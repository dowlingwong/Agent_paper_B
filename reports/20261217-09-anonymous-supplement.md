# writer/20261217-09 · P0 anonymous supplement, local first assembly

for: coordinator

1. [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/2fbaff8b00c432f801782d286b592eefbd31f521) · `writer-20261217-09-anonymous-supplement` · verified remote tip `2fbaff8b00c432f801782d286b592eefbd31f521` from manuscript main `3e124b6c67175f1661a9787896394d8720a5fbf5`. Six packaging files only. No merge, ZIP upload or external checker.
2. Exploratory observation on [writer -09](https://github.com/dowlingwong/Agent_paper_B/blob/b8bcd951d2ea7c305498c8b0837366879fb2a6cf/tasks/writer/20261217-09-anonymous-supplement.md) · released summaries suffice for a local evidence bundle. The complete anonymous companion is missing. Keep the two other project citations flagged as extracts. Coordinator to review the tool and resolve the citation package before submission.
3. Writer technical PASS · 8/8 tests, identical rebuild, clean scans, 15 files, 47,121 bytes. SHA-256 `3c88bbe1041e54ac302314b27da0f9746c08d03816d0afd18fed075be93f96d2`. The file stays at `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-20261217-09/supplement.zip`. No new Science decision or evidence use.
4. Does improved prediction translate to better decisions and final gain? The one-step gate missed both criteria. Across 126 starts Kev minus the task index was +0.231 noise units, adjusted p = 0.129. Neither family rejected. Comparing whole policies cannot isolate the current edit. Science `20261216-b-leadingones-result-v1` supported the auxiliary consistency check only.
5. Research inputs `c573f4e620b51e8a623c1319566a4afe30174f9e`, queue `b8bcd951d2ea7c305498c8b0837366879fb2a6cf`, report parent `1608a7d8a2e1bd91c34327b4f1b13b5265045e59`. No research code change. Author names, area, contribution type and AI use remain open. No §4A, L1 or M1 figures. Preserve -06 for conditional M1 scoring.

## Rules and contents

[ICML instructions](https://icml.cc/Conferences/2027/AuthorInstructions) allow supplementary manuscripts and code or data. Code may be ZIP or PDF. Anonymize all material, supply anonymous references, remove identifying authorship and licence text from submitted code, and include only shareable material. The 50 MB limit covers the main PDF. No separate supplement cap found. Check the form at opening on 8 January. The [full-paper deadline](https://icml.cc/Conferences/2027/CallForPapers) includes the supplement, 22 January 2027 at 23:59 AoE. Authors and abstract due 14 January at 23:59 AoE.

[Inventory](https://github.com/dowlingwong/paper_B_manuscript/blob/2fbaff8b00c432f801782d286b592eefbd31f521/supplement/README.md) and [input paths, SHA-256 and exact selections](https://github.com/dowlingwong/paper_B_manuscript/blob/2fbaff8b00c432f801782d286b592eefbd31f521/supplement/release.json) cover C1, C2, prediction, replay, the gate, both D.3 families, HPO and LeadingOnes. The rule-family contrasts, usage and secondary fields match D.3a. LeadingOnes RESULT now includes the verdict and negative configuration caveat. TABLES is byte-identical. Proofs stay in the PDF. The masked decision index uses manuscript main. The internal ledger and unresolved proof checks stay outside. No third-party data, code, licences or weights included.

I selected only released aggregate fields and relevant passages. The amendment includes A§7 definitions. The diagnostics include the scope incident, estimation limits, unsupported pooling and corrected fold sizes. The synthetic timing example covers the cited comparison. These extracts do not stand in for complete anonymous documents. No closed or protected inputs, logs, receipts, §4A data, individual forecasts or training artifacts. No claim, signed bytes, attempt, limit or STOP changed.

| Member | Numeric tokens | SHA-256 |
|---|---:|---|
| README.md | 3 | `9e9e8f66bf22c78a3ce5056acc3d1d7df2986d7a26cdd522471ca693d568422b` |
| RECORD.md | 146 | `69f9663c7c4cee8f11030ec9a6cce7e62b9cd1945380f2328d72ae71148de8db` |
| RESULT.md | 29 | `72e3f615883d84eaf0b43a89aa3e4f8c382ffc80092d094d50b1a5accc46d043` |
| TABLES.md | 1141 | `812f6ab19b4353b74faf9da761a0d7b503c2f19c581868cb5b97b974f39ce429` |
| amendment.md | 168 | `2214970f7e2166b80c8b94616548a4aaf7ab675a6a2f2c2af00f17fbbb6d59d1` |
| c1.json | 2065 | `00fda2f621d83e275ec0e2e9b04ca95ef792c7a78ff287b655107024629ed944` |
| comparators.json | 142 | `496725aeac9823d606a94f78a594f832bbf5e69702974873237106be12425b4b` |
| correction.md | 103 | `c47d2b10022434208258890d4315e317873763ad562f1e40e01b028707940930` |
| decisions.md | 217 | `870838fd11e1011ab7e8a878a3a3aaac2e207f060c02b97e0ec026ce8f592c46` |
| deployment.json | 2059 | `03d463c92b751a150d0511ef531f0d0aa8c87c4e97200d60ee2c4a37bd16df17` |
| forecast.md | 223 | `9068f1c52fa9bc4dff00ca369cb48342f167178298969d700181eef8ffc5d60d` |
| gate.json | 438 | `57283779b4afcad6765562a16d9511d8fb5ccc70ffe0f783a8dbaa0477da78e6` |
| replay.md | 126 | `33f10eaf1ce5c71f8683c5198801d92a2ab163c46ee1ded0e02e83847e3397a4` |
| resources.json | 241 | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| verification.md | 105 | `c547be04f508297746fd51911e4c7d9bdf4584819471a07ceee3975735d1c1b5` |

## Reproduction and tests

From manuscript root with Python 3.14.5, Pillow 13.0.0 and PyMuPDF 2.2, use the commands in the inventory. Private terms and output live outside the manuscript. Ran `python3 -B -m unittest discover -s supplement -v`, two `build.py` runs to fresh names, `scan.py`, `cmp` on both ZIPs and receipts, `unzip -t`, per-member digest checks and `git diff --check`. The complete packaging suite passed. No research suite needed.

All 7,206 signed numeric tokens matched in order for selected content before masking and after decompression, including identifiers and dates. JSON numeric spellings also matched the selected original fields. This is equality on the extracts. The local receipt `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-20261217-09/final.json` contains per-file before and after digests, SHA-256 `544bff34c25c42c055f877151bc6f2a65d39b61668c27592986718326e400460`.

No identity matches in text, names, decoded JSON keys or values. Fixed ZIP attributes, no owner extensions, comments or paths. No PDF or image in the ZIP. Separate tests detected names in escaped nested JSON, compressed PNG description and PDF subject, ZIP owner fields, unsafe names, paths, mail and commit traces. The numeric mutation and input-list mutation were refused. A terms scan cannot guarantee anonymity for future attachments.

All README latexmk builds exited 0 with eight body pages and impact on p9. No overfull boxes or unresolved references. No LaTeX edits.
- Observed non-pass · 50 total pages, 224 TBD · `33326b2844b0cb0da8d526925cdef467de66a9e0392805b70a25a0d0c54d9bb5`
- Preview pass · 48 pages, 252 TBD · `d0e0b06b717312d332380ea2ad87559216bfe6dc7e1040163d7dad2df0a7ac88`
- Preview STOP · 45 pages, 78 TBD · `b7005fd2702b0b5a41044d91d6abb459e955d95f00611d20eaec08722088e50b`

## Jobs and retained paths

Compute `64069ae887455838ae692f9b0e6e224c079c9cfd` reports `pbc-20261217-26-kev-copy` active (pane %45, PID 51617), verification pending. Kev fits 27/27. §4A v3 REVISE, -27 part 2 waits for -24. LeadingOnes `pbc-20261216-17-lo-formal` DONE and read spent. Gate and C1 reads and the A5 forecast file stay closed. Digits, LeadingOnes -07 and P2 D.3c STOPs preserved. No server access or job changes.

Shared inventory 321/32 worktrees, 20/20 branches. Zero additions. Reviewers must check budget, prior owner release, clean detached state, exact approved SHA and `--check-reuse`. Preserve fresh evidence. Report path, full SHA and dependencies on release. No pruning, branch deletion or detaching another worker.

- Writer -08 accepted. Released its reporting use at the report parent above. Reused the verified idle detached writer slot `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-round-20261215-check.jtbl8CNf/fixture` in its existing reporting repository. Hold at the resulting coord/writer tip for technical acceptance.
- Retain `/Users/wongdowling/Documents/agent_paper_B/.claude-worktrees/paper_B_manuscript/.writer-20261217-09-build` at manuscript `2fbaff8b00c432f801782d286b592eefbd31f521` and private index, objects, local archive and builds under `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-20261217-09` for review.
- Inherited shared `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a`, `/Users/wongdowling/Documents/agent_paper_B-workers/writer`. Dirty claim sheet, manuscript and scratch reconciliation pending. No collection release. No new temporary local name.
