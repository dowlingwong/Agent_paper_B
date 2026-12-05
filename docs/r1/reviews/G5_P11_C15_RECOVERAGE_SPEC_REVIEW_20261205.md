# Independent tier-E review of the G.5 P11 C15 re-coverage specification

Task `local/20261205-02`. Reviewed commit `0ab623f36ad80586429875f8c0cbd5869e3a8e82` on `local-20261205-02-c15-recoverage-spec`, based on published `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`. This review covers the desk specification and companions. The coordinator still needs to publish the accepted fix, bind its exact hashes, record the author's decision and require a separate execution coverage review.

## Source and authority

The candidate adds only the three files in `docs/r1/proposals/g5_p11_c15_recoverage_20261205/`. `git diff --check` passes. The original C15 package compares byte-identical with `fa155bef77802204772a9bb3f8831d93eba9a6eb`; the original SPEC's SHA-256 is `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe`. The original tier-E coverage review, including the final-tip recheck of `09574f9e3205d7a8982626407ca78c50e6b51817`, covers the retained label-free metadata lane. The revised command executes the synthetic lane and binds the retained `roster.py` import.

| Reviewed file | SHA-256 |
| --- | --- |
| `SPEC.md` | `a2eb62cb23753e44a7c341b2e8d02ab22550de805c9211cec2034813a768cacf` |
| `authority.py` | `d8f9e50f557e43fc66b4810b7802279ffc6664c5eadc25751f9bdbad6e9dc37c` |
| `synthetic.py` | `1e4bbde156a3d9e53ee3820f9f34b8e6fa3125f243f12852c932ff43964a2bf7` |
| Accepted `roster.py` import | `19476b89ee5e8bd286a516163aa167865b343ffb951cea16ff23ccaf779c0e24` |

Against the exact published PLAN, a simulated dated author cell constructed from the SPEC's text passed with the real signed train/dev row present. The guard refused missing and duplicate rehearsal approval, a T1 test release row, a missing train/dev row, a wrong SPEC hash, a wrong companion tip, a wrong fix commit, a wrong manifest hash and an unresolved fix placeholder. The command block passes `bash -n`. The seven-path manifest reproduced the Compute candidate's manifest byte for byte, SHA-256 `636359788e34f538ef1b996aaca8a9a0227a24950f1d1e8c5e5f8704544be36a`. This is a developer check of the presently available correction candidate. The signed row must name the actual published fix base and manifest after the production correction's independent review.

## Fixture boundaries

The fixture hashes its own YAML bytes using the harness-format canonical serialization and verifies that the raw hash differs. Each scratch world commits the YAML to a private fixture repository, points the generated family paths at it and uses the assembly's normal Git call. Positive assembly and integrity replay therefore exercise the actual node-spec fetch and digest checks. The addendum deployment loader remains a generated fixture input, with the established private paper ref providing synthetic authority. Negative controls substitute one raw digest at a time. In the Titanic case the seven main nodes retain the canonical values, so the control checks the addendum failure before any main seal access. The sealed-reader constructor and run check tripwires, audit-hook open recording and output/access-log assertions jointly enforce the required boundary.

## Developer checks and verdict

I used an isolated checkout with a private simulated publication ref at Compute candidate `4694361e6cd15303406e857bb9048e88ef457a7a`, Python 3.12.8 and harness `897d83c8efa364ec2fdd37288241cc42e01d7274`. In a separate private Git publication simulation, the exact SPEC command refused a missing author row before creating its fixture directory.

I reproduced both raw-digest refusals and checked the primary release receipt in my scratch. I independently checked both completed cases and both refusal records from the Local developer run after comparing its runner and candidate bytes with the reviewed inputs. The developer output JSON SHA-256 is `0392e665c35a2009386aa3c2a25119550ddaf70a2055d8050fe6310369ca9d59`. All 14 listed artifact digests match the generated scratch files. The main and Titanic raw-digest controls both gave the named node-spec STOP with zero seal opens, access logs and assembly outputs. Both positive releases contain the same eight primary nodes and release 544 train plus 272 dev labels, with 816 test-assigned source labels withheld and zero evaluation rows. Integrity passes, both test paths refuse, and Forest Cover appears as a descriptive sibling only in its paired synthetic case. The primary build gives Titanic the MLGym route and the two Student-t nodes ν = 5 with `sd_matched`.

All inspected payloads were generated scratch fixtures. The future signed execution needs its own accepted coverage record. The full `r1/tests` base/candidate comparison is recorded by the local worker.

FINAL VERDICT: ACCEPTED @ 0ab623f36ad80586429875f8c0cbd5869e3a8e82
