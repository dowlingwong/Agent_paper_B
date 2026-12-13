# Automated research under a fixed budget

An LLM proposes edits to a training setup. A control policy decides which edits to evaluate, keep or verify
under worker-run and manager-call budgets. Worker evaluations are noisy. Independent fresh-seed audits measure
the improvement of the final configuration over the start.

| Project | Current question | Start here |
|---|---|---|
| Paper B | When does a better proposal forecast change decisions and improve the audited final result? | [Paper B plan](canon/PAPER_B_PLAN.md) and [manuscript](https://github.com/dowlingwong/paper_B_manuscript) |
| Paper C | Can we predict when looking ahead will change the preferred action and verify the benefit at the end of search? | [Paper C plan](canon/PAPER_C_PLAN.md) and the [development branch](https://github.com/dowlingwong/Agent_paper_B/tree/paperc-esyn-scaling-20261122/paperC) |

## Start here

- [Canonical plans, compute and agent roles](canon/README.md)
- [ICML work order and experiment designs](docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md)
- [Documentation index](docs/r1/README.md) and the [dated decisions in PLAN §10](docs/r1/PLAN.md#10-open-decisions)
- [Live task queue and state](https://github.com/dowlingwong/Agent_paper_B/tree/coord/coordinator)

The dated PLAN decisions govern execution. The short files in `canon/` summarize them. The next-phase runbook
defines the work sequence from design through audit and writing. Signed evidence notes, reports and reviews
live in `docs/r1/`.

## Start the Paper B workers

This guide assumes the Mac checkout already has the locally provisioned launcher at
`tools/start_workers.py`. From that checkout, run `python3 tools/start_workers.py`. The launcher fetches `origin`, creates a separate
worktree for each worker beside the repository under `agent_paper_B-workers/`, and sends each worker an initial
prompt to read the published queue. Worktrees start from `origin/main`. Workers put deliverables on task branches
and reports on their role branches. Later launches reuse live sessions and worktrees. The launcher locates the
recorded Coordinator even under another tmux name, or resumes that same Claude session with Remote Control.
The coordinator breaks the [next-phase runbook](docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#7-dispatch-and-run-the-queues)
into task cards and keeps one ordered queue per role in `STATE.md`. Workers take the next ready card immediately
after a task and check again every 30 minutes when idle. The Coordinator runs a separate
[30-minute inspection](coordinator.md#every-30-minutes). For a new holder follow the
[takeover and restart instructions](coordinator.md) before launching any workers.

| Role | Model | Reasoning effort | Client and session |
|---|---|---|---|
| Coordinator | Claude Opus 5.5 | Session setting | Claude Code, `paperb-coordinator` |
| Compute | DeepSeek Flash (`deepseek/deepseek-flash`) | Provider default | DeepSeek Harness (`dsh` headless), `paperb-compute` |
| Local / Implementer | StepFun Step-5 | Provider setting | DeepSeek Harness via the local Step-5 adapter, `paperb-local` |
| Writer | GPT-6.3 Astra (`gpt-6.3-astra`) | High | Codex CLI signed in with ChatGPT, `paperb-writer` |
| Design | Selected for each handoff | Session setting | Existing writer or coordinator workflow |

The Mac launcher is local to this checkout and is not tracked. The
[Writer launcher patch](docs/r1/runbooks/WRITER_ASTRA_LOCAL_20261213.patch) preserves its
13 December changes for recovery. The original Mac launcher already includes them. On another
copy check the existing settings and patch applicability before restoring anything.

These are the 13 December worker settings. Confirm the effective adapter on restart. The local
launcher can pass the default Codex model string to a Step-5 worker without using that model.
The [batch protocol](docs/r1/runbooks/BATCH_EXECUTION.md) sets the active-job polling interval.
The worker idle check handles task intake separately from Coordinator inspections.

Sign in to Claude Code and sign in with ChatGPT in Codex CLI before launching. `codex login status` shows the
active sign-in method. Compute needs `dsh` and Node.js 24.9 or newer for the installed DSH version. On the Mac,
the launcher finds Homebrew's `dsh` and uses the Node installed beside it.

If the Mac checkout has the local `tools/setup_dsh_shell.zsh` helper, source it once from that checkout. This
installs a `dsh` function in `.zshrc` that selects Homebrew Node for DSH. Run `dsh web` and configure
`deepseek-official` in Models. The stock headless profile disables the credential store. The Compute launcher
enables it so the worker can use the key saved in Models under the same `DSH_HOME`.

To verify DSH after setup or an upgrade, run `python3 tools/start_workers.py --check-compute` from the
checkout. It uses the worker's provider, model and credential patch for one read-only prompt and returns
`DSH_OK` when the model responds. This check runs outside tmux and leaves the Compute queue and journal alone.

For a handoff, `python3 tools/start_workers.py --stop-legacy` waits for the old Local and Writer turns and their
subagents to finish, checks their worktrees are clean and panes detached, and exits both Claude workers. Start
the replacements with `python3 tools/start_workers.py --role local --role writer`. The launcher reuses their
worktrees. Use `--compute-model`, `--local-model` or `--writer-model` to select the corresponding client's model ID.

To switch a live Compute session to DSH, wait until the worker has reported its round and is idle, then press
`Ctrl+C` in `paperb-compute` and detach. Start or retry Compute with
`python3 tools/start_workers.py --role compute`. DSH first reconciles recorded and live remote jobs, then
takes ready work. Detached jobs continue during the handoff. The pane should show `Compute dsh recovery`
followed by `Compute dsh work`. If recovery stops with `MISSING_CREDENTIAL`, verify the saved DeepSeek key
and use `--check-compute` before restarting.

Use `tmux attach -t paperb-compute` from a normal terminal or `tmux switch-client -t paperb-compute` from inside
tmux. Press `Ctrl-b` then `s` to switch sessions, or `Ctrl-b` then `d` to detach. A worker pane stays available
after the client exits, so you can inspect startup errors. Use the Coordinator's session name from the launch output.

To see the same coordinator in **Claude App → Code**, run `/remote-control Paper B Coordinator` inside its
Claude session, then confirm the session appears under that name from the same Claude account.

## Status as of 26 Nov 2026

Both T0 sweeps are audited and their train/dev labels are released. The offline gate is unread and the
matched-budget D.3 campaigns are pending. By the 26 Nov decision, frozen A3 and A5 run in D.3b regardless of
the offline gate outcome. The eight T1 noise floors are sealed and the G.5 label runs are in preparation.
Paper C is at the controlled-environment and development-census stage. Its chosen interaction-rich census
candidate is fixed-memory, variable-length sequence training.

## Repository layout

| Path | Purpose |
|---|---|
| [`canon/`](canon/README.md) | Paper plans, compute inventory and agent SOUL files |
| [`docs/r1/`](docs/r1/README.md) | Runbooks, authorizations, reports, reviews and decision history |
| `papers/manuscript/` | Submodule pin for the reviewed Paper B revision in [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) |
| [`papers/r1/`](papers/r1/) | Paper B manuscript snapshot from before the migration |
| [`r1/`](r1/), [`sweep2/`](sweep2/), [`tools/`](tools/) | Experiment and audit code, batch wrappers and tools |
| [`results/r1/`](results/r1/) | Committed outputs and provenance with evidence class recorded |
| [`archive/`](archive/README.md) | Historical paper route, manuscript and legacy code |
| [`_to_delete/`](docs/r1/recovery/c3-fixtures-20261031/README.md) | Staged historical files, some of which are pinned recovery inputs |

Host deployments use the pinned [autoresearch harness](https://github.com/dowlingwong/autoresearch_harness).
[COMPUTE.md](canon/COMPUTE.md) records host capabilities, availability snapshots and the current routing.
Use the project's published branch and signed launch note when an experiment requires them.

Writer and Overleaf use [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) directly. With access to the manuscript repository,
run `git submodule update --init -- papers/manuscript` to check out the exact revision recorded here.

## Checks

```bash
make r1-test AR_HARNESS_ROOT=../autoresearch_harness
make r1-e2e
make legacy-test LEGACY_PY=/path/to/python3.13
```

For branch retirement and archive provenance see [the hygiene audit](docs/r1/reports/REPO_HYGIENE_AUDIT_20261126.md)
and [BRANCHES.md](docs/r1/BRANCHES.md).
