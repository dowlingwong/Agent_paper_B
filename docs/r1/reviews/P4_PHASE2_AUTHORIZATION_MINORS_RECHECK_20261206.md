# P.4 phase 2 authorization minors — independent Tier E recheck

Task `local/20261206-14`. Published base `623d34c703088bec6d92d233f013de16d3954d9d`.
Reviewed candidate `e1ee93634eb6541f05f191dd13ac292cf0bf0b81`.
Reviewer: fresh Codex review agent `p4_review`.

**Verdict: ACCEPTED for m1–m3.** Scope covers the authorization fixture and the draft text.
The project-signed spec and the note containing its commit remain pending, with their own recheck.

- **m1** — The first candidate `2fbe7cb036c0cc88d8582834eafdbaa0b780b51d` accepted a valid
  255 spec and refused a note that changed the threshold. It did not exercise the spec parser's
  fixed-255 check. The reviewed revision adds a correctly shaped synthetic spec with integer 254
  and verifies that `launch_spec()` refuses it. The fixture verifies a genuine synthetic one-file Git
  signature and `authorize()` accepts the 255 publication. It refuses a changed note with the stale
  PLAN digest and a 254 note whose updated digest appears in the published PLAN.
- **m2** — The unsigned draft states that the launcher fixes the reporting threshold at 255 and
  the run ID at `trackp-p4-p2-a5-20261206-a`. Changing either requires a new launcher review.
- **m3** — The draft preserves the exact PLAN decision template and places the author quote
  in the dated heading or surrounding prose. The template row's SHA-256, including its newline,
  is `c4db4a53019df48d1912854a063a6faf0c4f7d7069edbc9edc24c89948581183`.

Independent run from a detached checkout with a fresh absolute temporary directory and the
`hupdate` Python environment:

```bash
python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_trackp_p4_phase2_launch.py r1/tests/test_trackp_p4_phase2.py
```

**16 passed in 17.79 s.** The fixture uses a real local Git publication and synthetic SSH signer.
Earlier release prerequisites and the production origin URL check are simulated. The reviewer
also checked the diff for whitespace errors and confirmed that neither the launch spec nor the
project signers file changed. No protected data or production credentials were used.

| Binding | SHA-256 |
| --- | --- |
| Unsigned draft | `6737974d1c60ae0119a2484ba79efc6907b8b8f13a9e720ed6d55c6ae20ada8c` |
| Exact launch spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Project public signers | `665fa89aefe6e68e0aa45888169f8492770d8b23c15a72c7828b8e697cbd4ac4` |
