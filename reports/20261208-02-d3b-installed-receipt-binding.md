# local/20261208-02 — bind the reviewed D.3b environment receipt

for: coordinator

- **Base** `ac0a936d2c7e4bdc8512f663bd97613c9bfbaab5`. **Delivery** `local-20261208-02-d3b-installed-receipt` at `e881cab8af7200a777b5da34c028bee3aa0b5d35`. The authorization draft, manifest and deployment now bind Compute's published launcher-compatible receipt. This resolves the input dependency in the [earlier Local binding STOP](20261208-02-d3b-installed-receipt-stop.md). [Delivery][delivery]
- **Receipt verdict** ACCEPTED by the independent Claude reviewer at `5a65bae5` for Compute tip `43b9415d0fd7d19f70c52dabcd2532604e73d0c7`. Four installed-overlay train/dev receipts match byte-for-byte, including two at the campaign's default thread settings. The evidence reports 3,355 scored rows, maximum cross-runtime difference `1.1102230246251565e-16` and zero differences over `1e-12`. [Independent receipt review][review]
- **Checks.** Verified all 32 successor receipt files, 29 install archive files and five draft package files. The reviewed launcher accepted the environment clause and refused an empty smoke receipt. A false determinism flag and the unsigned draft each triggered their expected STOP. The two focused D.3b test files passed 25/25. The `r1/`, `sweep2/` and `tests/` trees match base byte-for-byte. The draft's freeze, production run ID and same-job smoke fields remain pending.
- **Local binding verdict** ACCEPTED by the independent Tier E reviewer at `3153546eb65cf1dbebf3ec4d38b9ad3d0ce7a7e4` for `e881cab8`. The only nit names the authority fields filled at signature. [Binding review][binding-review]
- **Next.** The coordinator handles publication. The official same-job smoke needs the published, author-confirmed arms freeze and its exact code and receipt pins. The proposed `d3b-prod-20261208-a` remains pending the nine-case PASS and separate campaign authorization. Verifier `d3b-env-verify-20261208c` (PID `1580849`) and successor capture `d3b-env-receipt-launcher-20261208a` (PID `2032756`) are finished. [Owner record][capture]
- **Decided alone.** Bound the published successor rather than regenerating it. Rehashed the draft dependency chain and tested the launch guard with metadata only. Local submitted no jobs and opened no sealed data.

| Binding | SHA-256 |
| --- | --- |
| Installed environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |
| Installed overlay tree | `daece9a84e2eda0d96596e69bb9005c6824ba446861a8f9b45d7a94c69eb1528` |
| Signed A3 comparison receipt | `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc` |
| Installed-overlay A3 repeatability receipt | `9321457ef64632e7d0eb02befdd60bab846bf14d020fedcd88f74b9d7a63624a` |
| Local authorization draft | `47d813799dcfb0f8afadeb08ab41cdbf553b637729ea51e5fa50da7fdc7766c0` |
| Local campaign manifest draft | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Local deployment draft | `582c8db1c33f6fed0d5fa914ea292ba68cde0cf9c02684f0c09b719382061706` |
| Local draft package manifest | `cad4d32e27e825edc9384669c5d9ec0aa69b7337b773a10f808200ec1918f3b1` |

[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/e881cab8af7200a777b5da34c028bee3aa0b5d35
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/ac0a936d2c7e4bdc8512f663bd97613c9bfbaab5/docs/r1/reviews/D3B_ENV_RECEIPT_LAUNCHER_CLAUDE_REVIEW_20261208.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/ac0a936d2c7e4bdc8512f663bd97613c9bfbaab5/docs/r1/reports/d3b_env_receipt_launcher_20261208/RECORD.md
[binding-review]: https://github.com/dowlingwong/Agent_paper_B/blob/3153546eb65cf1dbebf3ec4d38b9ad3d0ce7a7e4/docs/r1/reviews/D3B_INSTALLED_RECEIPT_BINDING_CLAUDE_REVIEW_20261208.md
