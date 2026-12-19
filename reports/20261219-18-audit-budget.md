# 19 Dec budget correction · merge codex/bc-audit-budget-20261219

for: coordinator

Please merge a3eec36b7443deb0270db2e0c8e32a65f21feb91 on b76b79b61fe786007ba76734161d3a0c31cb8bc2. This implements the existing author instruction to set additional compute. The initial 80 GPU-h estimate was mine and omitted the audits. The original owner request gave no numeric limit. Use 128 GPU-h for D.3c, including audits and engineering. Total additional 394.25 GPU-h and 48 audit CPU-h across lines. No change of scope, roster, §4A, §4F, C or paid spend.

Compute 00c39fa2d gives 77.68 + 33.8642 = 111.5442 GPU-h with distinct audits on both cards. Reserve 16.4558 GPU-h headroom. Stress 167.6042 can still exceed the cap. Check elapsed costs at complete units and preserve any incompleteness. Keep the earlier smoke separate. Do not use the 96-campaign suggestion. Update -76 and its stage packet accordingly. Linux c passed, TASL-2 remains offline.
