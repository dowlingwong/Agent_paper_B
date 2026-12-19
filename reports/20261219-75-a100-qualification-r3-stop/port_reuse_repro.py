#!/usr/bin/env python3
"""Local CPU-only reproduction of the r3 failure: bind without SO_REUSEADDR on a port
whose listening server has just stopped fails; with SO_REUSEADDR it succeeds."""
import socket, threading, time

s0 = socket.socket(); s0.bind(("127.0.0.1", 0)); port = s0.getsockname()[1]; s0.close()
srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", port)); srv.listen(1)

def run_srv():
    c, _ = srv.accept(); c.recv(16); c.sendall(b"ok"); c.close(); srv.close()

t = threading.Thread(target=run_srv); t.start()
cl = socket.socket(); cl.connect(("127.0.0.1", port)); cl.sendall(b"x"); cl.recv(16); cl.close(); t.join()
time.sleep(0.05)
for reuse in (False, True):
    s = socket.socket()
    if reuse:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("127.0.0.1", port)); print(f"reuse={reuse} bind=OK")
    except OSError as exc:
        print(f"reuse={reuse} bind=FAIL {exc}")
    s.close()
