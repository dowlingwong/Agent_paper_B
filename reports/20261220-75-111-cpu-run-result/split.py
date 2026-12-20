"""Split read.out into status.txt and evidence/ (untar the base64 tarball). Local only."""
import base64
import io
import os
import tarfile

D = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(D, "read.out")).read()
i = t.find("== TARBEGIN")
j = t.find("== TAREND")
open(os.path.join(D, "status.txt"), "w").write(t[:i])
raw = base64.b64decode(t[i + len("== TARBEGIN"):j].strip())
open(os.path.join(D, "evidence.tgz"), "wb").write(raw)
out = os.path.join(D, "evidence")
os.makedirs(out, exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tf:
    names = tf.getnames()
    tf.extractall(out, filter="data")
print("tar bytes", len(raw), "members", len(names))
