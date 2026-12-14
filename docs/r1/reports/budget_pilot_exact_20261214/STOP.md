# local/20261214-01 · Private exact check STOP

Queue 55c83254a, main dceffdd786a99481bb62b21486ad6ad9a2a82adc.
Under R1-B-BUDGET-PILOT-COSTING and the 06:15 ruling this is a private
collision check only. No registration, launch or device replay. Keep the
first draw. No master, raw seeds or private map belong in Git.

The 56 instances, 560 audits, 17,920 verification draws and one master
had no hits in the 83 distinct intervals. Of 26,880 proposer draws,
**33** intersect the pinned registry. All 45,417 integers are distinct
and none hits the additional checked points. Overlapping descriptors
count the same hits twice. The deduplicated total includes Track S audit
and oracle ranges and Paper C audits. Prior actual D26 streams and later
Paper C reservations remain mandatory at launch under the ruling.

## Reproduction for the private checker

Local restricted directory /private/tmp/pb141-private-inputs on the Mac.
Compute may independently read provisional.json for the collision check.
Do not rerun check.py, publish the inputs or send them to a search worker.
Use Python 3.11 and NumPy 2.4.4. Reconstruct the 7 start hashes from
editable paths only via d3.adapter.config_sha256 on clean harness
9bb416805175149eb87b71f28d77530572aa4bce. Each node has eight distinct
instance seeds assigned before the shuffle. Local drew the master once
with secrets.randbits(32), using exclusive creation. Use the existing
master only. Reproduce the first stream at nonce zero from budget_pilot.py
at 4bc8c502d, PCG64 order, cells and caps, manager_seed for steps 1–80
and revisions 0–2, paired verification and ten fresh audits. Flatten all
purposes once per shared stream. Check the 88 descriptors at 10cd31084
as half-open after adding one to closed upper ends, plus sweep instance,
declared D.3 seeds and Paper C point claims. Hash compact sorted ASCII JSON.

This preflight intentionally stops at the first candidate map. It is
not the accepted runner output. The runner requires complete prior D26
inputs and searches up to 256 nonces for an available stream. The current
ruling and Writer 5c42d055 require STOP on collision and no redraw. No
nonce search or registry completeness override was applied. Coordinator
must settle whether fixed pre-assignment nonce derivation is permitted
before any further work. Keep production off and retain this failed map.

| Item | SHA-256 |
|---|---|
| Provisional map, registry field bound to snapshot bytes | 4f74ea15b1a85265ad8656be02f257ac3ccd7a9b92a65c05dc341536dbce70e8 |
| Start hash dictionary keyed by node | 3a6354cf691db3649d0c8635c3c48ef33f87b74424784d699167ed0235c2a3f2 |
| Private check script | 485d81183cbb763f88f9a89308559192b0e5e5e7e1b3cc593e47a8447e2bfc63 |
| Registry metadata | b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6 |
