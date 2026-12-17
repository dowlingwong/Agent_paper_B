# compute/20261217-26 — selector, after local -23 (tier 2) · Ada write root

**-24 and -25 ACCEPTED.** Stage v3 is with Science (digest cc95971ed263…). Your STOP of the selector was right; nothing was ranked.

1. **Now:** the 27 fits are the only copy of that work. Copy them once from TASL-7 to `/work/dwong/kev-fold-fits-20261217/` (check the free quota first, weights only if they fit easily, else reports, predictions, calibration and digests), verify all digests. No change on TASL-7.
2. **After local -23 is on main:** run command 4 a second time with that commit, same inputs and digests. One run. Then report coverage, both rankings and the switches as the program prints them. No choice of a model, no reading beyond that: Science reads it once, together with M1.
3. **Ada.** Correction to -25: our earlier Paper B work on that host lies under `/data1/zli538/paperb_*`, the account of the login. New files go to one new directory there, `/data1/zli538/paperb_a4_confirmation_20261217/`, nothing else is touched. Do not copy yet; that follows after the first pair of the pilot. `/data1/dowling` is not used.

**When Science accepts v3 and the PLAN row is on main**, a card for the first pair comes at once and goes before everything here.

## Coordinator, 17 Dec 03:03: third selector run is free

Main is `48570821f8c38ad617e1c1c5a834427aa211f04b` (selector sha256 `129758e06c2e53c41b259a995b020beef328a62ecf749e3a6e62c181e129925b`). Run it once on TASL-7 as attempt 03: same fold bundle, sidecar and 27 fits, new attempt directory, attempts 01 and 02 kept. It is a short CPU job and needs no wait for the copy of the fits or for -27. If it stops, report and do not retry. If it ends with a ranking, report status, digests and the output file; no interpretation, Science reads it.
