# local/20261213-22 · Independent desk review of D.3c health adapter

## Round 1 · CHANGES REQUIRED

Reviewed 47d91caba6b38c113b783f595c06f7326662ce0e in a separate clean checkout.
Adapter SHA-256 3f5f1a18b83526f5a004a4019bee1552828e65ea50659a2d93d51ae38a7652ae.
All 18 focused tests passed with harness 9bb416805175149eb87b71f28d77530572aa4bce.
No remote access, deployment or campaign.

**H1.** Refuse incomplete or ambiguous health bodies. In a separate loopback
probe using the fixture, the upstream sent HTTP 200, Content-Length 99,
the 15 bytes `{"status":"ok"}`, then EOF. The adapter returned 200 with a full
attestation. The bounded read in health() can return a short body without
raising. Check the unique valid fixed length against actual bytes, reject
conflicting or unsupported framing and add regression coverage. Keep the
size limit.

**Other checks.** The PID argument selects the process. Each successful
probe checks live stat identity, executable name, IPv4 listener inode and
descriptor, lease path and file identity, exclusive whole-file flock via
fdinfo, and one GPU UUID for the PID before and after the health request.
An inherited flock is checked on the open file description. The relay
preserves the binary request body and query in both tested framing modes.
The gated stream test proves a first response segment reaches the client
before the upstream finishes. The actual driver accepts matching synthetic
health and model records and refuses each identity mismatch.

**Deployment constraints.** The exact eight-key identity schema in
r1/c3/d3c_smoke.py rejects a ninth key. The coordinator must approve where
the adapter hash is bound before any deployment. Keep the original binary
digest and bind the adapter endpoint consistently. The proxy needs its
own port on a specific address while the upstream remains on 8095.
Compute must verify the live descriptor and lock representation and the
trusted nvidia-smi executable. Matched suite and Tier E review are separate.
