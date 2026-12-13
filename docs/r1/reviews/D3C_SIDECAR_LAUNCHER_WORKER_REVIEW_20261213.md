# local/20261213-23 · Independent A5 launcher review

**ACCEPTED for P-1 launcher code at 1aa56d377973e7e456f94a04ec83e626c36cbb06.**
Deployment remains held. The coordinator must resolve the post-load memory
check below, obtain Tier E acceptance and bind the actual launch materials.

The launcher SHA-256 for pins.sidecar is
`ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857`.
Use the absolute external launcher path as sidecar_runtime_path. I checked
the card, review a41e00d73 P-1 and the unchanged e277cf48 smoke driver,
placement evaluator and A5 service. The frozen manifest SHA-256 is
`8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd`.
The original serve.py remains bound to
`70062c60e2d987d7b2368e12965d48ff9f08819e64e20840150d1ce30ba73a5e`.

The driver authenticates the launch and runtime and holds GPU and CPU
leases. The launcher checks its file pin, runtime hash and argv, verifies
the clean trees, imports the frozen deployment from the launch checkout
and delegates artifact and calibration checks to bind_d3c_a5. The serving
path selects FrozenA5Loader. The pre-load probe requires the assigned
TASL-2 UUID, exclusive parent lease, all three reserve terms and an empty
card. An exclusive intent records ownership and the exact loopback port
before loading. The driver must still verify the live PID on the GPU
after health and before the fixture. The intent alone proves no residency.

I ran all 22 focused tests in a separate checkout. An independent isolated
Python -I -B probe exercised main with synthetic Git, lease, GPU and A5,
the full command and runtime binding, checked the environment and recorded
argv, raised a real SIGINT at fake health, observed stop and exited zero.
No remote access, device, model, protected data or experiment was used.
Matched full-suite results are separate.

## Pre-launch dependency outside the launcher

At e277cf48, run_smoke calls _admissions both before and after service
startup. LocalHostProbe reports raw free memory. The C8 beside_worker
check still requires worker + sidecar + headroom after the sidecar is
resident. The proposed 8,192 + 9,360 + 2,048 = 19,600 MiB leaves only
4,964 MiB occupied on a 24,564 MiB card at the second check. If occupancy
matches the Ada peak, admission will STOP. The TASL-2 peak is unknown.
The coordinator and Tier E reviewer should settle feasibility before any
attempt. Keep the signed thresholds and the driver's fail-closed checks
intact. This verdict grants no launch or retry authority.
