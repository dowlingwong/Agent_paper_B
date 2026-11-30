# compute/20261130-08 — Paper C (b): can the proposer forward be self-contained without a new credential?

Your receipt (merged `ecece303`) found the deepthought-origin forward to Ada refused (publickey). Before any credential decision goes to the author, check the
**reverse direction with existing access only**: from `zli538@ucrtasl`, does `ssh -o BatchMode=yes -o ConnectTimeout=15 dwong@<deepthought host> true`
succeed (directly or via the same jump the ETP hosts already allow)? If yes, test once an Ada-origin `ssh -N -R 18095:127.0.0.1:18095` held by a job-owned
process on Ada, verify from deepthought that 127.0.0.1:18095 answers the temporary proposer `/health` with the bound digest, then stop everything (server,
forward, tmux) and record the stop state. **Constraints:** do not create, copy, read or print any key or credential file; do not edit
`authorized_keys` or ssh config on any host; BatchMode only; nothing else runs on Ada card 2 if a Paper B queue needs it. Also: estimate (b)'s output
bytes from the spec (12 roots × 20 runs) against `/work/dwong`'s 4.48 GiB free and state whether `paths.out` should move to `/ceph`.
Record + review; report on `coord/compute`. Result decides: Ada-origin route (no author credential decision), or the author chooses between a restricted
credential and the Mac two-hop.
