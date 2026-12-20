set -u
# compute -75 add. 114: read-only idle-card probe (<= 1 per 30 min). Pinned producer from the read-only
# bundle store, hash-checked against the 1efe727b8 manifest (3085c279...). No writes on Ada.
S=/data1/zli538/paperbc_ada_20261219/b4f/proof-code/4f163556f3cd6c9b
echo "== host $(hostname) now $(date -u +%FT%TZ)"
P=$(find "$S" -maxdepth 4 -path '*/r1/c3/b4f_busy_probe.sh' -type f | head -1)
echo "== probe path ${P#$S/}"
echo "== probe sha256 $(sha256sum "$P" | cut -d' ' -f1)"
echo "== BEGIN_RAW"
env -i PATH=/usr/bin:/bin LC_ALL=C bash "$P"
echo "== rc $?"
echo "== END_RAW"
echo "== done $(date -u +%FT%TZ)"
