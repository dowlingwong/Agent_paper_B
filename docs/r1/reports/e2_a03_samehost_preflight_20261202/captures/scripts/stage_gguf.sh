#!/bin/bash
set -euo pipefail
D=/ceph/dwong/paperc_a03_20261202
URL=https://huggingface.co/bartowski/google_gemma-4-31B-it-GGUF/resolve/619aca7589c72be65dd968de8602ad23d68b5c14/google_gemma-4-31B-it-Q4_K_M.gguf
OUT="$D/models/google_gemma-4-31B-it-Q4_K_M.gguf"
EXP_SIZE=19598489952
EXP_SHA=2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75
if [ -f "$OUT" ]; then
  S=$(stat -c%s "$OUT"); H=$(sha256sum "$OUT" | cut -d' ' -f1)
  [ "$S" = "$EXP_SIZE" ] && [ "$H" = "$EXP_SHA" ] && { echo "ALREADY_VERIFIED size=$S sha256=$H"; exit 0; }
  echo "EXISTING_MISMATCH size=$S sha256=$H"; exit 2
fi
echo "START $(date -u +%FT%TZ) url=$URL"
curl -L --fail --retry 5 --retry-delay 10 --continue-at - -o "$OUT.part" "$URL"
S=$(stat -c%s "$OUT.part"); echo "DOWNLOADED size=$S $(date -u +%FT%TZ)"
[ "$S" = "$EXP_SIZE" ] || { echo "SIZE_MISMATCH $S"; exit 3; }
H=$(sha256sum "$OUT.part" | cut -d' ' -f1); echo "SHA256 $H"
[ "$H" = "$EXP_SHA" ] || { echo "SHA_MISMATCH $H"; exit 4; }
mv "$OUT.part" "$OUT"
printf 'size=%s\nsha256=%s\nsource=%s\n' "$S" "$H" "$URL" > "$D/receipts/gguf.sha256"
echo "DONE $(date -u +%FT%TZ) $OUT"
