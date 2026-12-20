set -eu
umask 077
echo "== launch pbc-20261220-75-proof01b-754cabd2"
cd /data1/zli538/paperbc_ada_20261219/b4f
test ! -e "pbc-20261220-75-proof01b-754cabd2"
test ! -e proofs/proof-01b-t95-injob
tmux has-session -t "=pbc-20261220-75-proof01b-754cabd2" 2>/dev/null && { echo "session exists"; exit 3; }
mkdir "pbc-20261220-75-proof01b-754cabd2"
cd "pbc-20261220-75-proof01b-754cabd2"
base64 -d > proof01b.sh <<'B64'
c2V0IC1ldQp1bWFzayAwNzcKIyDCpzRGIEdQVSBjb250YWlubWVudCBwcm9vZiAxYiAoY29tcHV0
ZS8yMDI2MTIxOS03NSBhZGQuIDExMikuIFJ1bnMgb25seSBhZnRlciB0aGUgQ29vcmRpbmF0b3Ig
cmVjZWlwdAojIHJlcG9ydHMvMjAyNjEyMjAtcHJvb2YtcmVjZWlwdHMvcHJvb2YtMWIudHh0LiBU
aGUgdG11eCBzZXNzaW9uIGtleSBpcyB0aGUgam9iIGRpcmVjdG9yeSBuYW1lLgpCPS9kYXRhMS96
bGk1MzgvcGFwZXJiY19hZGFfMjAyNjEyMTkvYjRmCkNPREU9JEIvcHJvb2YtY29kZS80ZjE2MzU1
NmYzY2Q2YzliClBZVz0kQi9ydW50aW1lL3ZlbnYtOWJiNDE2OC9iaW4vcHl0aG9uClQ9JEIvcGJj
LTIwMjYxMjIwLTc1LXIxNzUtcmVuZGVyLTFlZmU3MjdiL291dC9wcm9vZi0wMWItdDk1LWluam9i
Lmpzb24KWD03NTRjYWJkMmE5NDdiNzc0MGFhODM3NGY4ODA3MzQxNWM2MTA5ZmZlNWI5YmM0MmZh
MmVjY2IyMGYzMjRlNzE0CmJhc2U9JFBXRAprZXk9JChiYXNlbmFtZSAiJGJhc2UiKQpta2RpciAi
JGJhc2UvdG1wIgooY2QgIiRDT0RFIiAmJiBzaGEyNTZzdW0gLS1xdWlldCAtYyBjb2RlLm1hbmlm
ZXN0KQplY2hvICIkWCIgPiB0ZW1wbGF0ZV9zaGEyNTYudHh0CmRhdGUgLXUgKyVGVCVUWiA+IHN0
YXJ0ZWQKdWlkPSQoaWQgLXUpCmVudiAtaSBIT01FPSIkYmFzZSIgUEFUSD0vdXNyL2xvY2FsL2Jp
bjovdXNyL2JpbjovYmluIExBTkc9Qy5VVEYtOCBUWj1VVEMgVE1QRElSPSIkYmFzZS90bXAiIFwK
ICBQWVRIT05ET05UV1JJVEVCWVRFQ09ERT0xIE9NUF9OVU1fVEhSRUFEUz0xIFhER19SVU5USU1F
X0RJUj0iL3J1bi91c2VyLyR1aWQiIFwKICBEQlVTX1NFU1NJT05fQlVTX0FERFJFU1M9InVuaXg6
cGF0aD0vcnVuL3VzZXIvJHVpZC9idXMiIFwKICAvdXNyL2Jpbi9zeXN0ZW1kLXJ1biAtLXVzZXIg
LS1zY29wZSAtcCBEZWxlZ2F0ZT15ZXMgLS1xdWlldCAtLXVuaXQ9IiRrZXkiIFwKICAiJFBZVyIg
LUIgIiRDT0RFL3Rvb2xzL2I0Zl9wcm9vZl9sYXVuY2gucHkiIHJ1biAtLXRlbXBsYXRlICIkVCIg
LS10ZW1wbGF0ZS1zaGEyNTYgIiRYIgo=
B64
echo '63b75782306cde644ebaf5b19919f4a36cd7d54e4051328a777dfdba3b63ce6f  proof01b.sh' | sha256sum --quiet -c -
tmux new-session -d -P -F "#{session_name} #{pane_pid}" -s "pbc-20261220-75-proof01b-754cabd2" -c "$PWD" 'bash proof01b.sh >run.log 2>&1; rc=$?; echo $rc >rc; if [ $rc -eq 0 ]; then echo status pass; else echo status fail; fi >status'
date -u +%FT%TZ
date -u +%s
