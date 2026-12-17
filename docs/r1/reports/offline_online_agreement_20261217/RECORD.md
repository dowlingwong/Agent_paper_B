# Offline utility and terminal gain: rank agreement of A2, A3 and A5

Registered descriptive analysis (e) of the D.3 pre-declaration (R7). No released result of it was found, although the function and both inputs are released. Computed on 17 Dec 2026 from released summaries only, with the released function. No test, no verdict, no change to any frozen decision.

Per task, Kendall's tau-b compares the order of the three policies by one-step utility in replay with their order by mean terminal gain in live search.

| Task | tau-b |
|---|---:|
| digits | -0.33 |
| tabular | 0.33 |
| breast-w | -0.33 |
| climate | -0.33 |
| credit | 1.00 |
| ionosphere | 1.00 |
| sonar | 0.82 |
| **Mean, 7 tasks** | **0.31** |

Reading limits. Three policies give only a few possible values per task, and one exchanged pair moves tau by 0.67. On breast-w the three mean gains lie within 0.001 task noise units of each other, so their order carries little information. On sonar, A2 and A3 have equal utility. The two columns come from different starts and price a saved run differently. No interval is given, because none was registered. The values describe seven known tasks. They do not show that offline utility predicts terminal gain, and they do not show the opposite.
