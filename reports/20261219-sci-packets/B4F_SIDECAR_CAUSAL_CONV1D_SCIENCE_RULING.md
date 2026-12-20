# Science ruling · 20261220-4f-sidecar-causal-conv1d · ACCEPT · 20 Dec 2026

Request digest `724da5b236ec0e0713fd16d89127833cf590f12445b8441b3662bea669b6dd04`.

## Handoff

§4F design draft — Ada K/P sidecar kernel fidelity

1. Accept a locally compiled causal_conv1d 1.7.0 as a prospective substitute for the v2.2 compiled implementation. Prefer (ii) if authorized reuse preserves the P.4 HOLD and its build provenance verifies the pinned source hash, torch 2.6.0+cu124, ABI=0 and architecture list `8.0;8.9;9.0`. Otherwise choose (i) prospectively from the verified source. Record effective flags, compiler, CUDA toolkit, wheel hash, installed tree and linked libraries. Rebind the runtime and dependent pins. Disclose local compilation and lack of binary identity.

2. Exclude (iii) from the current timing basis, even if a timing sample passes. Reference convolution would require a separately assessed prospective change of environment, numerical validation and timing basis. No fallback or selection between builds after observing timings or outcomes.

3. Before reliance, verify ABI, imports, C12 linkage and actual compiled dispatch for prefill and cached update through the real GPU sidecar. Verify FLA resolution and the fixed offline settings. A CPU probe override cannot establish this. Use the same frozen serving path for both arms and calibration. Retain the single bound Ada UUID, eight-input conformance within 339 seconds, shorter/intermediate coverage and every component and matched-mean 1.25 STOP. Preserve failures and existing spending and attempt limits.

4. Historical fit kernel identity is unnecessary unless explicitly frozen or required for a reproduction claim. Record TASL-7's path as unknown. Preserve the exact refit recipe, sealed weight lineage, independent CPU implementation before K and eight independent forecast/decision checks per arm before qualification. Check finite outputs, numerical agreement under prospectively fixed tolerances and discrete decisions including ties and boundaries. For inherited calibration, establish that the kernel was irrelevant or demonstrate transfer under those checks and the applicable timing requirements. Otherwise withhold reliance pending an authorized prospective calibration. Stop on unresolved discrepancies.

## Rationale

Matching source, effective build configuration, deployed execution paths and measured timing provides a defensible fidelity criterion without requiring identical binaries. An image build import check establishes availability but cannot alone establish historical dispatch. Timing agreement cannot establish numerical validity, and common torch versions cannot establish kernel identity. The independent forecast and decision checks address the risk that numerical differences change K/P behavior.

## Limits

Design only. The two supplied records do not verify historical runtime dispatch, wheel provenance, numerical transfer or matched timings. The 8h r3 REVISE ruling and its outstanding conditions remain intact. Preserve the owner pause, HOLD, STOPs, seals and closed reads. No installation, GPU proof, execution, additional expenditure or release is authorized.
