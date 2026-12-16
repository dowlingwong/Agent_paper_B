# compute/20261216-01 — P0 · actual resource inventory, including the new host `dual-v100` (tier 2, read-only)

Source: owner restart 16 Dec; canon/COMPUTE.md "Dual V100 qualification" and §5. Access: `ssh dual-v100` (key already set up; never ask for or read a key or
password). SSH aliases on this Mac: `deepthought`, `deepthought2`, `tasl2`, `tasl7`, `ada_server` (ProxyJump through tasl2), `dual-v100`.

Coordinator observation, 16 Dec 03:28 CET (verify, do not copy): dual-v100 answers as user `dowling`, 40 logical CPUs, 121 GiB RAM with 117 available, `/` 218 GB
with 159 GB free (the owner reported 512 GB — find the rest or report it absent/unmounted), 2 × Tesla V100-PCIE-16GB, driver 580.196.07, 373 and 7 MiB used; GPU 0
drives a live desktop session (gnome, firefox, ptyxis) that must not be disturbed. TASL-7 card free (48 MiB). deepthought: 4 TITAN X free. deepthought2:
both L40S shared, about 13 GB used each. TASL-2: SSH timeout, so Ada is unreachable as well.

Do:
1. dual-v100: `lscpu` topology and NUMA, RAM, all block devices and mounts (`lsblk`, `df -h`), both GPU UUIDs, driver, free memory, processes, CUDA/PyTorch present or not,
   Python versions, container tools, outbound network to GitHub/PyPI/Hugging Face, permitted project directory (propose one under the account's home), transfer route.
   No sudo, no system package install, no reboot, no change to the desktop session.
2. Qualify CPU and GPU separately. CPU: create one project venv in the project directory and run a small pinned test. GPU: check that the PyTorch build you pick still
   ships kernels for V100 (sm_70, Volta) — recent CUDA builds dropped it — then run one small tensor + one small-model check on ONE explicitly selected card
   (prefer GPU 1, no display). Budget 16 GB per card, never 32. V100 has no bfloat16 hardware support: record which precision works.
3. Isolation: propose lease files (`gpu0.lock`, `gpu1.lock`, `cpus-<set>.lock`) and CPU sets like TASL, leaving cores for the desktop.
4. One table for ALL hosts (time, GPU model/driver, total and free GPU memory, foreign processes by count, CPUs, RAM, disk, scheduler state, reachable or not).
   Keep "unreachable" apart from "busy". Retry TASL-2/Ada once per round; do not poll in a loop.

Done when: the table and a schedulable-slot list are reported (CPU eligibility of dual-v100 may be delivered before its GPU result). Do not hold any other card for this one.

**Rules for this card.** R1-BC-THREE-TIERS: tier 1/2 work needs no Science review, no signature and no formal review loop; run the affected tests and
report. Anything meant to support a paper claim is tier 3 and waits for its Science stage. No new worktree (321/32, additions frozen) and no local branch:
use the slot named in STATE.md "Slots" after you confirm your own release and run `tools/worktree_budget.py --check-reuse`. Push detached HEAD to the remote
task branch. Deliver partial results as soon as they exist. If this card blocks, report the blocker once and take the next card in the same round.
