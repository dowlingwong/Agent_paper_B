# local/20261203-04 — Paper C: prepare the digits A/A restore launch package for review (no collection; Paper B first)

Per the Paper C core memo on `main` `d6f221a2` ("Next decision") and the stage design §§2–5: prepare, for independent review, the 12-point A/A restore
check (must pass 12/12 with bitwise key-metric parity on the pinned CPU layout): exact runner, runtime, fresh seed namespaces, budgets, Paper B-safe
resource window, sealing checks, and an unsigned stage authorization draft. **No run that collects new trajectories** — that needs the author's stage
authorization, which the coordinator brings once the package is accepted. Paired-fork work stays out of scope until a recorded restore pass and the
author's explicit release. Lower priority than any Paper B card (T1 release work comes first).
