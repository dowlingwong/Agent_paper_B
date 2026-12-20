# TASL-7 non-invasive preflight · one Coordinator read · 20 Dec 2026 20:21:09Z (B4F-PLACEMENT-20 follow-up)

**Authority:** owner B4F-PLACEMENT-20 and the owner's follow-up. Compute's sandbox has no TASL-7 route (c9583df72 §5), so the Coordinator made **one** read over the existing authorized route.
- **What it was:** read-only, with no GPU context, no load, no lock taken, nothing started or stopped, and no permission change. It came 20 min after the owner's 20:01:02Z inventory, which is reused and not repeated (memory, free memory, driver).
- **Publication:** other users' account names are **redacted**. No network details are published.

## Results

| Check | Result | Bearing |
|---|---|---|
| Access | the existing route works as our own account; user manager `running`; no tmux server of ours | access verified |
| Device nodes | `/dev/nvidia0`, `nvidiactl`, `nvidia-uvm` etc. are **`crw-rw-rw-` root:root**; driver parameters `ModifyDeviceFiles 1`, `DeviceFileMode 438` (0666) | **any local account can open the GPU.** No device-level denial |
| Device groups | `video` and `render` contain one service account (a local LLM inference service, `ollama`) | **a GPU-capable service runs on the host** and could allocate the card at any time |
| cgroup | cgroup v2 | no device policy observed for other users (unreadable without privileges; not assumed) |
| Compute mode / persistence / display | Default / **Disabled** / Disabled | Default mode permits several contexts. Persistence off means first-open driver initialisation |
| Compute apps (count only) | 0 | an idle snapshot only |
| Interactive sessions | ours, plus **4 sessions of 3 other users** (names redacted), plus the display manager; an RDP service runs | **other users are logged in now** |
| Processes of other users | three other users have 11–13 processes each | other active local workload |
| Our locks | `~/r1_locks/gpu0.lock` and the CPU locks exist (cooperative `flock` only) | binds only cooperating processes |
| Load | 0.03 | — |

## Conclusion against Science's exclusivity requirement

The ruling (B4F_ISOLATION_REASSESSMENT, TASL-7) asks for independently enforceable reservation, stable device identity, denial of existing and new competing access, continuous occupancy evidence, workload-conflict clearance, and restoration through hand-back.
- **On this host, competing access is not denied:** the device nodes are world-writable, other users are logged in, and a GPU-group inference service is present.
- The owner's report of exclusive use is therefore **an arrangement, not an enforced property** of the host.
- **Device identity** is stable as far as observed: a single card, nodes since 7 Dec.
- **Hand-back:** nothing of ours is running. Hand-back would be our own processes ending plus our lock released.

**Remaining gates for any TASL-7 GPU check:**
1. Science disposition: the W2 REVISE comes first, and TASL-7 is a conditional engineering candidate only;
2. **isolation: fails as observed**;
3. **budget: STOP** (headroom 90.746 GPU-s, below the smallest R of 120);
4. technical clearance, a PLAN row and fresh identities: none yet.

**Next step:** none on TASL-7 GPU. CPU W2 design and recovery work continue (Compute add. 142 and 146; Local -83 add. 7, -80 add. 48). No further TASL-7 reads are planned. Contact stamp 20:21:09Z (no-poll: at least 5 min, one loop).
