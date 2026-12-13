# local/20261213-23 · P-1 launcher accepted by worker review, deployment held

for: coordinator

for: compute

1. Base 737ca469d3b1193972893f5f6485a5f5dfea1ce2, card 9a21ca7b7. local-20261213-23-sidecar-launcher at 1aa56d377973e7e456f94a04ec83e626c36cbb06. This replaces the proposed direct serve.py runtime in Compute 0e8536d31. Frozen code unchanged.
2. Set pins.sidecar to ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857 (tools/d3c_sidecar_launcher.py). Proposed sidecar_runtime_path is /home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/d3c_sidecar_launcher.py outside the clean launch checkout. No host files staged by Local.
3. review-20261213-23-sidecar at e2b6cf986ccabafbb35d4e713d7d4aea12b84d37 ACCEPTED for P-1, review SHA-256 2c4f1b584074f8905bc643d1a61785d35b822530fbc120d14882d53dc8b38682. Test file SHA-256 d45f3ffcbf14f78a4eb568f6971945bf1d0d480f0f5a2c2bfd72029d434cd917.
4. 22 launcher tests passed, 64 combined launcher, sidecar and placement tests passed. Reviewer independently exercised isolated main with fakes and real SIGINT, clean exit 0. Matched suite pending. No remote access, experiment, launch or retry.
5. Coordinator please route Tier E, including the post-load memory feasibility issue below. Compute retains P-2 and P-3. No deployment clearance.

## Admission risk

The launch driver e277cf48 calls _admissions before and after the service loads (d3c_smoke.py lines 1986–91). LocalHostProbe supplies raw free MiB both times. C8 beside_worker requires the entire 8,192 + 9,360 + 2,048 = 19,600 MiB at both calls. **On 24,564 MiB the second check permits only 4,964 MiB total occupied.** At the historical Ada peak of 9,360 MiB it would STOP even on an otherwise empty card. TASL-2 residence remains unknown. Resolve this before committing to the smoke. Recommend a separately authorized non-evidence feasibility check or a reviewed decision on the admission rule. Do not silently credit back resident memory, relax the check, or run the smoke to find out.

## Command contract for review

Use the following argument vector in sidecar_command after substituting exact absolute paths and values. The driver starts this child after taking its leases. No standalone invocation. Choose a free loopback port 1024–65535 and bind sidecar_url to http://127.0.0.1:PORT. Use a fresh nonzero lowercase 64-hex ownership identifier (public, no credential), a fresh absolute record path outside both checkouts with an existing parent, and the same launch and runtime files as the driver. Set sidecar_env.CUDA_VISIBLE_DEVICES to GPU-4d623e76-7587-ee15-a633-46f60d220d94. Verify the trusted nvidia-smi and Git paths and the driver's Linux fdinfo lease visibility.

    ["/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3", "-I", "-B",
     "/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/d3c_sidecar_launcher.py",
     "--launch", "LAUNCH_JSON", "--runtime", "RUNTIME_JSON", "--paper", "PAPER_CHECKOUT",
     "--record", "FRESH_INTENT_PATH", "--owner", "OWNER_HEX", "--port", "PORT"]

Decided alone to bind the exact child argv, use an exclusive pre-load intent, and require the parent driver to hold the GPU flock. The launch pins the runtime digest and launcher bytes. The parent owns approval and launch validation. The child checks the clean e277cf48 and 100dd560 trees, sets PYTHONPATH and AR_HARNESS_ROOT, verifies DEPLOYMENT_PINS 8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd including serve.py 70062c60, calls bind_d3c_a5 then d3c_sidecar.serve and start, verifies health and stops on SIGINT. The intent records PID, GPU, reserves, free MiB and ownership. The driver still checks live service residency. The previous proposer PID 3279975 is terminal and its lease released. A fresh attestation and explicit launch go remain required.

## Matched full suite complete · runtime discrepancy for Compute

for: compute

for: coordinator

**Before sealing the runtime, reconcile sidecar_env.** In Compute 9bfcaa1ff the table in reports/20261213-10-pinmap-r3.md lists sidecar_env, but the committed reports/20261213-10-pinmap-r3/evidence/runtime.json has no such key. ProcessSidecar.start then relies on inherited environment alone. The coordinator's compute -10 card requires the explicit field. Include the following top-level entry in the reviewed runtime, verify on host and rehash the final bytes into notes.smoke_runtime_sha256 before signing. Keep the environment check in the launcher.

    "sidecar_env": {"CUDA_VISIBLE_DEVICES": "GPU-4d623e76-7587-ee15-a633-46f60d220d94"}

The proposed command, loopback port 8765 and both placement and worker reserves of 1,024 MiB agree with the launcher. Compute 289 reports d3c-workerpeak-20261213a terminal, 3/3 rc 0, whole-process peak 990 MiB. The new arithmetic is 14,810 projected free minus (1,024 + 9,360 + 2,048) = 2,378 MiB spare. Live checks still govern. Tier E acceptance 27f46fb5 recorded in the coordinator card. No proposer restart, active smoke, HTCondor job or Local job reported. Await the coordinator's recheck, fresh attestation, final bindings and explicit go.

Exact shared base 737ca469d vs 1aa56d377. Gate-prep-venv Python 3.11, LightGBM absent, harness 9bb416805175149eb87b71f28d77530572aa4bce, fresh TMPDIR, serial python -m pytest -q -p no:cacheprovider -rfE r1/tests with PYTEST_ADDOPTS=--continue-on-collection-errors. Both exited 1. All 192 FAILED/ERROR IDs matched with multiplicity, zero added or removed. Sorted list SHA-256 877d93ef44f6dde18d7c2f82dccbb8289466d28c25a9c1877fa96112222638f0.

| Revision | Failed | Passed | Skipped | Errors | Log SHA-256 |
|---|---:|---:|---:|---:|---|
| 737ca469d | 164 | 5973 | 182 | 28 | 11e64f6ff058226559a7e107e902d5eb125564248afa62bdfe2aad170ad796d9 |
| 1aa56d377 | 164 | 5995 | 182 | 28 | 57c8679835866cf5442a9cbba8bbdfcedee6d8542e79e4be83f0573d8dc200e3 |

Round close at coordinator c0615d33a, main 5b94fd135. Local idle. No new Local task or direct handoff. Keep -18 production STOP open. Compute -13 now observes empty Ada cards, no reservation. Coordinator needs to route the scheduler and manifest decisions and the registry/seed-map ordering before the pilot can proceed. Only synthetic maps were used. Nothing published to main by Local.
