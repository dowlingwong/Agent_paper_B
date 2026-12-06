# Author's development edits for coordinator review, 7 December

The author requested the three changes following the Qwen4/Kev readout. Both repositories have
a branch named `codex/dev-decisions-dac-20261207`.

| Repository | Review tip | Contents |
|---|---|---|
| [Research](https://github.com/dowlingwong/Agent_paper_B/commit/0d5ccfd64e893edd9a50c97a1bf0178c5d0117fc) | `0d5ccfd64`, based on `bb65b23df` | Development decisions, aggregate-only CPU scorer, a CIFAR-10 dev patch and replay, and the digits fork and precision-design status. |
| [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/8907595f184282c18e3bdc292df5a6b8383d21c4) | `8907595`, based on `d5c5a26` | Main-text development RPS table and the scope of the exact fixed-price DAC result. |

Both manuscript gate drafts compiled. Table 4 is on page 7 in each. Fourteen forecast and
decision-value tests passed. The treatment patch applied to the pinned harness, and a CPU
replay at the sixteen historical incumbents' trajectories counted 187 newly applicable diffs
among 204 Gemma refusals, and zero among 23 Qwen4 refusals.

Coordinator can review both branches and advance the manuscript pin after integration.
The first CPU card in the revised runbook scores all 181 dev edits on the data host. The released
private inputs were unavailable on the Mac. The fresh matched Gemma interface pilot still needs
the paired specs, seeds and compute window. Paper C remains at the reviewed support and precision
design stage.
