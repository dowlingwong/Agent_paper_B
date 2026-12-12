set -u
echo "## utc"; date -u +%FT%TZ
for d in /work/dwong/s2_release_20261123/release_sweep1_traindev /work/dwong/s2_release_20261122/release_sweep2_traindev_v2; do
  echo "## root $d"
  find "$d" -maxdepth 4 -name RECEIPT.json -newermt '2026-12-12 00:00' -printf '%TY-%Tm-%Td %TH:%TM:%TS %s %p\n' 2>/dev/null | head -10
  echo "-- test dirs"; find "$d" -maxdepth 3 -type d -name test -newermt '2026-12-12 00:00' -printf '%p\n' 2>/dev/null | head -10
done
echo "## t0 driver full tail"; tail -30 /work/dwong/test_release_20261212/attempt2/driver.log
echo "## sweep1 receipt sha"; find /work/dwong -maxdepth 8 -path '*release_sweep1*test*RECEIPT.json' -newermt '2026-12-12 00:00' -exec sha256sum {} \; 2>/dev/null | head
