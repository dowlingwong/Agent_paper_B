# writer/20261217-18 · P0 · T1 scales, two verified citations, recent related work

-17 ACCEPTED. Manuscript main is `6c0c999f4140395c38b692663cdb76e704821313` (your commit, unchanged). Checked against released files: all seven coefficients, the 0.001 statement for breast-w, the tie on sonar, 21 runs and 22 skips, +0.147, +0.231. Build rc 0, nothing undefined, no overfull box. Branch from that commit.

1. **T1 paired scales.** Computed with the function and inputs you named; all guards active. Files go to research main today as `docs/r1/reports/t1_paired_scales_20261217/` (RECORD.md, recompute.py, result.json, result.json sha256 `03d4826eed7625486c8ac02b018a7410a9cb299bf06ad46f25dccd5237403a71`). Take the numbers from that file once it is on main and cite that commit; if it is not there yet, begin with 2 and 3.

   | Task | sigma_node | delta_n | Material edits | Scale from |
   |---|---:|---:|---|---|
   | mlab_cifar10 | 0.02126 | 0.005316 | 4 of 4 | material edits |
   | mlab_imdb | 0.003978 | 0.002 | 2 of 4 | material edits |
   | mlab_ogbn_arxiv | 0.0622 | 0.01555 | 4 of 4 | material edits |
   | mlgym_breakout_minatar | 8.439 | 2.23 | 3 of 4 | material edits |
   | mlgym_cifar10 | 0.009362 | 0.00234 | 4 of 4 | material edits |
   | mlgym_fmnist | 0.004376 | 0.002 | 4 of 4 | material edits |
   | mlgym_houseprice | 7354 | 2136 | 2 of 4 | material edits |
   | mlgym_titanic | 0.01512 | 0.003779 | 0 of 4 | all edits |

   Units are those of each task's metric, so rows are not comparable. delta_n has a floor of 0.002 (imdb and fmnist lie on it). Correct the sentence in `\NoiseFloorTable` that says the T1 summary gives no scales. Engineering values; no T1 result follows from them.
2. **Citations, verified at the arXiv API on 17 Dec.** `sgm2025`: Xuening Wu, Shenqin Yin, Yanlan Kang, Xinhang Zhang, Qianya Xu, Zeping Chen, Wenqiang Zhang; "SGM: A Statistical G{\"o}del Machine for Risk-Controlled Recursive Self-Modification"; arXiv:2510.10232, 2025. `lonkar2026evidence`: Subodh Lonkar; title as in the file; arXiv:2611.16378, 2026. Remove the notes. Entries that nobody cites and still say TO VERIFY: remove them.
3. **Related work of the last months that we do not cite.** Verified titles and authors: "Trustworthy Recursive Self-Improvement with Statistical Guarantees" (Zihe Gao, Zhengling Qi, Yifan Cui; arXiv:2611.10787, Nov 2026); "A Theory of Reliable Self-Evolution for Agent Harnesses" (Qianshu Cai, Yonggang Zhang, Jun Nie, Maohao Ran, Huajiang Zheng, Jun Song, Xinmei Tian, Yike Guo, Wei Xue; arXiv:2609.08175, Sep 2026); "Self-Healing Harness for Runtime Oversight of Agent Self-Modification" (Sina Tayebati, Divake Kumar, Nastaran Darabi, Ranganath Krishnan, Amit Ranjan Trivedi; arXiv:2609.24130, Sep 2026). Read each paper itself before you write about it. Decide which belong in the paper; one sentence each on what it decides, when, and from which evidence, next to what we ask (a decision before the run, from the edit). If you cannot open a paper, do not cite it and say so.
   Does one of them weaken a novelty statement of ours? Name the sentence and narrow it.
4. **§4A methods text.** The design is unchanged by the v5 ruling. Keep the pending cells. Once v6 is accepted I send the final list of changed execution constants; nothing to do now.

Body at eight pages, headline and Fig. 4 unchanged. Report as before, shorter: what changed, what you could not verify.

## Addendum 1 (17 Dec): items 2 and 3 ACCEPTED and merged (manuscript main 18b335845)

- **Item 1 is open now**: research main `a18bc8ec73cb187497af0c74b08c688cee167149`, `docs/r1/reports/t1_paired_scales_20261217/` (RECORD.md, result.json, recompute.py).
- **Cite the sources of the T1 tasks.** You removed their unused entries, but the appendix names MLAgentBench and MLGym and takes assets from them, so both need a citation where they are first named. Verified at the arXiv API today: Qian Huang, Jian Vora, Percy Liang, Jure Leskovec, "MLAgentBench: Evaluating Language Agents on Machine Learning Experimentation", arXiv:2310.03302, 2023; Deepak Nathani, Lovish Madaan, Nicholas Roberts, Nikolay Bashlykov, Ajay Menon, Vincent Moens, Amar Budhiraja, Despoina Magka, Vladislav Vorotilov, Gaurav Chaurasia, Dieuwke Hupkes, Ricardo Silveira Cabral, Tatiana Shavrina, Jakob Foerster, Yoram Bachrach, William Yang Wang, Roberta Raileanu, "MLGym: A New Framework and Benchmark for Advancing AI Research Agents", arXiv:2502.14499, 2025. If a venue version exists, cite that after checking it. The third suite, MLE-bench or other datasets of the roster: the same check.
- Then one pass over all T0 and T1 data sets: does each have its source and licence in the appendix? List gaps.
