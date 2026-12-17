# Science ruling · 20261217-b-l1-m1-development-reading-v1 · ACCEPT, support limited

Request digest f1c04b619c03fccfb8664cda881ccf8eefb3e01f29868a8b730cec82efb064f7. Copied verbatim by the Coordinator.

Correction to RECORD.md section 2, as ruled: 1e-4 minus 3e-5 in RPS is +0.000055 [-0.00046, 0.00052]. The record gave the sign of the opposite order.

## Rationale

L1 selected 3e-5 by minimum RPS and 1e-4 by maximum utility on the same development predictions. All-row Decision minus Pred utility was +0.00130 [−0.00284, 0.00601]. Correct the RPS direction to +0.000055 [−0.00046, 0.00052] for that ordering. Whole-start separation left 1,201 exact labelled matches. Lookup with same-edit backoff and history fallback outperformed both selected scores, and positive overall utility was concentrated in two tasks. These results establish neither memorization nor independent novel-edit performance. Fresh audit seeds alone cannot establish outcome isolation.

## Limits

Development interpretation only. L1 intervals condition on fitted models, resample starts within eight tasks and omit selection and multiplicity adjustments. M1 reused 181 edits from 21 starts for earlier selection, has unknown overlap and zero no-effect target mass throughout. Utility intervals and calibrated utilities were not independently checked. Exclude invalid GLiDE two-card inference and report Lightning as no valid readout. No pilot v4 ruling, execution, expenditure, protected read or release authorized.

## Handoff

1. Use this exploratory L1 wording. “On 940 development rows without a labelled training match on task, configuration and edit, Kev-Pred reduced RPS against history-only by 0.00473 [0.00323, 0.00619]. At price 0.1, Kev-Decision had negative one-step utility (−0.0590 versus zero for skipping). Its gains over history-only and run-all were unresolved, as was its difference from Kev-Pred.” For M1, calibrated with-minus-without-edit RPS was −0.0015 for GLiDE CPU, −0.0021 for D3-Ultra and +0.0043 for D3-Mini. None improved numerically on the task training mean. All reported unadapted forecast utilities were negative. Avoid claims of generalization, selector equivalence, calibrated decision gains or teacher superiority.
2. Prepare §4F P1. Redundancy is unestablished. The selectors chose different settings and reportedly disagreed on 1,353/6,423 actions. Small average one-step differences can conceal consequential trajectory differences. Specify a meaningful deployment effect and attainable precision before committing resources.
3. Lead the paper's descriptive analysis with the 940 rows. Retain all 2,141 alongside as the original selector population. Show the stricter 535-row sensitivity because 405 of the 940 reuse an edit under another configuration. On those 535, utility gains over history-only and run-all were nominally positive (+0.0224 and +0.0222), despite absolute utility of −0.0556. Label both restrictions post hoc. Keep the original selector choices.
4. Disclosure and a predefined split suffice for the total F−X policy contrast on new starts of known tasks, conditional on verified audit independence and permitted historical labels. Freeze a common training-exposure map before confirmation. Classify both arms' opportunities, including skips, by exact match, same task/edit under another configuration, or unseen task/edit. Report counts and outcomes by arm and task. Keep the paired start-level contrast primary. Diverging trajectories make these strata descriptive. A novelty or beyond-lookup claim requires a separate prospective control.
