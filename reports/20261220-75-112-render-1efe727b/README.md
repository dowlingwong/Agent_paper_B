# compute/20261219-75 add. 112 · r175: 1efe727b8 proof bundle stored, templates 1b–6b rendered (Ada, CPU only)

- Task: compute/20261219-75 add. 112. Base: coord/compute b4290865e, coord/coordinator 08faefd84 (re-fetched before intent; no revocation).
- Job: Ada tmux `pbc-20261220-75-r175-render-1efe727b` (pane 341610), submitted 11:39:49Z, finished 11:40:23Z, **status pass**.
  Journal: intent before submission, submitted with remote_id. Health link = round link (phase work); spacing 1202 s before
  the launch, 327 s before the read; both contacts stamped.
- Code: tip `1efe727b82b3366eb6df3a1fd2e83624a8431195` (Local ACCEPT ad9a3b2b2). Archive `code.tgz` sha256
  `4f163556f3cd6c9b06893f34f3d67a9c786253eadc582ee68a7db418c1001603`, manifest `091512c4…` (79 files) — the same bundle
  as add. 110/111 (built by `make_proof_bundle.py` at 1efe727b8). **Stored read-only once** at
  `b4f/proof-code/4f163556f3cd6c9b/` (created this job; manifest re-verified in place; 0 symlinks; 0 writable entries).
- Imports of all six proof-chain entry modules from the store: ok (Python 3.11.12, `venv-9bb4168`). Hold runtime torch CPU
  import: 3.12.10, torch 2.6.0+cu124, CUDA 12.4 (`CUDA_VISIBLE_DEVICES` empty; no GPU context).
- Templates (`render`, S2a `53354e84…` re-hashed per template, 4.7–5.8 s each):

| Tag | Span | Alone | Template sha256 |
|---|---|---|---|
| proof-01b-t95-injob | control_120 | in_job | `754cabd2a947b7740aa8374f88073415c6109ffe5b9bc42fa2eccb20f324e714` |
| proof-02b-t95-external | control_120 | external | `4ad82f056404979ce1f9c4ec1901f136108dd3e909f51afee6f5070868f043ec` |
| proof-03b-t339-injob | short_364 | in_job | `7849947ce0992ec62d49338189b5bf2c5665a5913054ab112495d619aaacbd31` |
| proof-04b-t339-external | short_364 | external | `92626681db2fbf20c9482c88eb05ff8ad2f359f3b7af4f08d4fd31e8e49cf2e0` |
| proof-05b-t501-injob | short_526 | in_job | `6b8e1b5cdce83f5b863a12dcb2b3c9e18d34b981634cc21f1832da44f5dff9e1` |
| proof-06b-t501-external | short_526 | external | `461d94ced6c0b87800bb4ea9a93f441ed7a95f44ad8f5d07ac9909b080472c85` |

- Real roots: `roots_before.txt` vs `roots_after.txt` differ only by the new `proof-code/4f163556f3cd6c9b` entry.
  `lanes/` and `leases/` empty, `lane-markers/` absent, `proofs/` holds only `proof-01-t95-injob` (evidence of the
  zero-spend STOP, add. 109). No `lanes/` entry matches any 1b–6b tag (checked before each render).
- Transport: `out/SHA256SUMS` and the payload `manifest` re-verified on the Mac after the read (`code.tgz` not copied back;
  its digest was checked on Ada).
- GPU: none. Ledger unchanged (increment 63,228 GPU-s undebited; spent 3,024). The debits in requests 1b–6b apply only at
  submission after each receipt.
- Not verified: anything on a real card (that is what proofs 1b–6b do). Ada cards 4–7 were all busy with foreign
  processes at 10:31–10:46Z (add. 110/111); no card probe was taken in this job.
