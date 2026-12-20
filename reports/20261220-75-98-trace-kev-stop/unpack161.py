"""Unpack the base64 tgz section of read161.out into out161/ (members are plain names, checked)."""
import base64
import io
import sys
import tarfile
from pathlib import Path

W = Path("/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/work-rbc-75-r161")
text = (W / sys.argv[1]).read_text()
b64 = text.split("== BEGIN_TGZ\n", 1)[1].split("== END_TGZ", 1)[0]
out = W / sys.argv[2]
out.mkdir(exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(base64.b64decode(b64))) as tf:
    for m in tf.getmembers():
        if not m.isfile() or "/" in m.name or m.name.startswith("."):
            raise SystemExit(f"unexpected member {m.name}")
        (out / m.name).write_bytes(tf.extractfile(m).read())
        print(m.name, m.size)
