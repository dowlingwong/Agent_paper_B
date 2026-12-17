# local/20261217-47 · P1 · §4A confirmation exports: three corrections

Tier 2. After the attacks of -46. Base: f45f820131b06921ae971809fbae8f1e2a586f19 on current `origin/main`.

-43 read in full, 11:49 CET, 17 Dec. The accounting, the guards and the walkthrough are right. Before the merge:

1. **Later differences are counted twice.** When the first difference is run against skip at E1, the keep decision of the same trial differs by necessity and is counted as a later difference. Nearly every start would then show one. Count **later trials** with at least one difference, only trials after the first differing trial, each trial once. Same for `starts_with_later_differences`. State in the definition that the histories differ from then on, so this count describes and does not compare.
2. **An arm that did not complete.** The pair check passes a pair whose arm ended as a documented STOP. The switch export then puts it into `agree_throughout` or a direction. Give such starts their own count `incomplete_starts`, outside the denominator, so that denominator + incomplete + unpaired = roster starts.
3. **Replay against the record.** The exposure export replays the kept edits. Compare the replayed final configuration of every COMPLETE arm with the one in its final snapshot by digest; refuse with a fixed code if they differ. Plant: one kept edit dropped, one kept edit changed.

Also sort the attempts before the gap check in `_load_accepted` (today it relies on the order of the paths).

Tests for the three, the two existing files, the walkthrough. The full suite runs once, at the end, when the Coordinator's suites have ended (card -46). Only these three files change.
