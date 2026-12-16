# writer/20261217-09 — P0 · anonymous supplement, first assembly from released files (tier 1)

**-08 ACCEPTED**, on manuscript main (`3e124b6`). Your report names the open part: there is no anonymous archive. §4A, L1 and M1 are not measured; this card does not wait for them.

1. Check the ICML 2027 rules for supplementary material (format, size, deadline, anonymity). Cite the page.
2. List what the paper refers to: C1, C2, the gate, D.3, LeadingOnes, proofs, configuration table, the three anonymous project references in `refs/anonymous.bib`. For each: released source, licence if third-party, needed or not. Leave out what no sentence of the paper uses.
3. Write a small build script in the manuscript repository that collects these files from a pinned research commit into one archive and removes names, accounts, host names, paths, repository addresses and commit links. A changed file keeps its numbers; show that the numbers are equal before and after.
4. Scan the finished archive: text, file names, metadata of PDF and images, JSON fields, archive owner fields. Planted: one name in a JSON field and one in image metadata must be found.
5. Only released files. No sealed, closed or protected file, no LeadingOnes `training.jsonl` or `fits.jsonl`, no §4A data, no logs, no credentials. If unsure, leave the file out and list it.

The archive stays local: no upload, no external checker. Branch from manuscript main, do not merge. Report: list of contents with digests, scan result, what is missing. Leave space for §4A, L1 and M1. Author fields (names, area, AI use) stay open.
