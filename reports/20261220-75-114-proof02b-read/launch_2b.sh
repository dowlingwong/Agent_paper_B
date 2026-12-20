set -eu
umask 077
echo "== launch pbc-20261220-75-proof02b-4ad82f05"
cd /data1/zli538/paperbc_ada_20261219/b4f
test ! -e "pbc-20261220-75-proof02b-4ad82f05"
test ! -e proofs/proof-02b-t95-external
tmux has-session -t "=pbc-20261220-75-proof02b-4ad82f05" 2>/dev/null && { echo "session exists"; exit 3; }
mkdir "pbc-20261220-75-proof02b-4ad82f05"
cd "pbc-20261220-75-proof02b-4ad82f05"
base64 -d > proof02b.sh <<'B64'
c2V0IC1ldQp1bWFzayAwNzcKIyDCpzRGIEdQVSBjb250YWlubWVudCBwcm9vZiAyYiAoY29tcHV0
ZS8yMDI2MTIxOS03NSBhZGQuIDExMikuIFJ1bnMgb25seSBhZnRlciB0aGUgQ29vcmRpbmF0b3Ig
cmVjZWlwdAojIHJlcG9ydHMvMjAyNjEyMjAtcHJvb2YtcmVjZWlwdHMvcHJvb2YtMmIudHh0LiBU
aGUgdG11eCBzZXNzaW9uIGtleSBpcyB0aGUgam9iIGRpcmVjdG9yeSBuYW1lLgpCPS9kYXRhMS96
bGk1MzgvcGFwZXJiY19hZGFfMjAyNjEyMTkvYjRmCkNPREU9JEIvcHJvb2YtY29kZS80ZjE2MzU1
NmYzY2Q2YzliClBZVz0kQi9ydW50aW1lL3ZlbnYtOWJiNDE2OC9iaW4vcHl0aG9uClQ9JEIvcGJj
LTIwMjYxMjIwLTc1LXIxNzUtcmVuZGVyLTFlZmU3MjdiL291dC9wcm9vZi0wMmItdDk1LWV4dGVy
bmFsLmpzb24KWD00YWQ4MmYwNTY0MDQ5NzljZTFmOWM0ZWMxOTAxZjEzNjEwOGRkM2U5MDlmNTFh
ZmVlNmY1MDcwODY4ZjA0M2VjCmJhc2U9JFBXRAprZXk9JChiYXNlbmFtZSAiJGJhc2UiKQpta2Rp
ciAiJGJhc2UvdG1wIgooY2QgIiRDT0RFIiAmJiBzaGEyNTZzdW0gLS1xdWlldCAtYyBjb2RlLm1h
bmlmZXN0KQplY2hvICIkWCIgPiB0ZW1wbGF0ZV9zaGEyNTYudHh0CmRhdGUgLXUgKyVGVCVUWiA+
IHN0YXJ0ZWQKdWlkPSQoaWQgLXUpCmVudiAtaSBIT01FPSIkYmFzZSIgUEFUSD0vdXNyL2xvY2Fs
L2JpbjovdXNyL2JpbjovYmluIExBTkc9Qy5VVEYtOCBUWj1VVEMgVE1QRElSPSIkYmFzZS90bXAi
IFwKICBQWVRIT05ET05UV1JJVEVCWVRFQ09ERT0xIE9NUF9OVU1fVEhSRUFEUz0xIFhER19SVU5U
SU1FX0RJUj0iL3J1bi91c2VyLyR1aWQiIFwKICBEQlVTX1NFU1NJT05fQlVTX0FERFJFU1M9InVu
aXg6cGF0aD0vcnVuL3VzZXIvJHVpZC9idXMiIFwKICAvdXNyL2Jpbi9zeXN0ZW1kLXJ1biAtLXVz
ZXIgLS1zY29wZSAtcCBEZWxlZ2F0ZT15ZXMgLS1xdWlldCAtLXVuaXQ9IiRrZXkiIFwKICAiJFBZ
VyIgLUIgIiRDT0RFL3Rvb2xzL2I0Zl9wcm9vZl9sYXVuY2gucHkiIHJ1biAtLXRlbXBsYXRlICIk
VCIgLS10ZW1wbGF0ZS1zaGEyNTYgIiRYIgo=
B64
echo 'f3dc97a605a18837ba989db7e6db014414d0326ef10968eb15ed547048f2c61a  proof02b.sh' | sha256sum --quiet -c -
tmux new-session -d -P -F "#{session_name} #{pane_pid}" -s "pbc-20261220-75-proof02b-4ad82f05" -c "$PWD" 'bash proof02b.sh >run.log 2>&1; rc=$?; echo $rc >rc; if [ $rc -eq 0 ]; then echo status pass; else echo status fail; fi >status'
date -u +%FT%TZ
date -u +%s
