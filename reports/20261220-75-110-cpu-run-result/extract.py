"""Extract the base64 tar from read_cpu01.out into evidence/ (flattened names) and list it."""
import base64, io, tarfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r173")
lines = (W / "read_cpu01.out").read_text().splitlines()
data = base64.b64decode(lines[lines.index("== TAR") + 1])
(W / "evidence.tgz").write_bytes(data)
out = W / "evidence"
out.mkdir(exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
    for m in tf.getmembers():
        if not m.isfile():
            continue
        assert not m.name.startswith("/") and ".." not in m.name.split("/"), m.name
        (out / m.name.replace("/", "__")).write_bytes(tf.extractfile(m).read())
for p in sorted(out.iterdir()):
    print(p.stat().st_size, p.name)
