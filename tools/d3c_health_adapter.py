"""TASL-7 D.3c health attestation and fixed-upstream HTTP/1.1 relay."""
import argparse
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import IPv4Address
import json
import os
from pathlib import Path
import re
import stat
import subprocess

UPSTREAM = ("127.0.0.1", 8095)
PROC = Path("/proc")


def require(ok):
    if not ok:
        raise ValueError("unverified upstream")


def gpu(pid):
    result = subprocess.run(
        ["nvidia-smi", "--query-compute-apps=pid,gpu_uuid", "--format=csv,noheader,nounits"],
        capture_output=True, check=True, text=True, timeout=5)
    matches = []
    for line in result.stdout.splitlines():
        owner, uuid = map(str.strip, line.split(","))
        if int(owner) == pid:
            matches.append(uuid)
    require(len(matches) == 1 and re.fullmatch(
        r"GPU-[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", matches[0]))
    return matches[0]


def identity(pid, lease):
    """Match the listener and exclusive flock to descriptors on the same live server."""
    require(type(pid) is int and pid > 0 and lease.is_absolute() and lease.resolve(strict=True) == lease)
    proc = PROC / str(pid)
    require(Path(os.readlink(proc / "exe")).name == "llama-server")
    record = (proc / "stat").read_text()
    actual_pid = int(record.split(" ", 1)[0])
    require(actual_pid == pid)
    start = int(record.rsplit(")", 1)[1].split()[19])
    listeners = []
    for line in (PROC / "net/tcp").read_text().splitlines()[1:]:
        cols = line.split()
        if cols[3] == "0A" and cols[1] in {f"{ip}:{UPSTREAM[1]:04X}" for ip in ("0100007F", "00000000")}:
            listeners.append(int(cols[9]))
    require(len(listeners) == 1 and listeners[0] > 0)
    info = lease.stat()
    require(stat.S_ISREG(info.st_mode))
    listening = locked = False
    for fd in (proc / "fd").iterdir():
        try:
            target = os.readlink(fd)
        except FileNotFoundError:  # unrelated transient connection
            continue
        if target == f"socket:[{listeners[0]}]":
            listening = True
        if target == str(lease) and os.path.samestat(info, fd.stat()):
            for line in (proc / "fdinfo" / fd.name).read_text().splitlines():
                parts = line.split()
                if (len(parts) == 9 and parts[0] == "lock:" and
                        parts[2:5] == ["FLOCK", "ADVISORY", "WRITE"] and parts[-2:] == ["0", "EOF"]):
                    major, minor, inode = parts[6].split(":")
                    # An inherited flock belongs to the open file description.
                    # fdinfo ties it to this process even when the creator exited.
                    if (int(major, 16), int(minor, 16), int(inode)) == (
                            os.major(info.st_dev), os.minor(info.st_dev), info.st_ino):
                        locked = True
    require(listening and locked)
    return actual_pid, start, listeners[0], info.st_dev, info.st_ino, gpu(actual_pid)


def unique_fields(pairs):
    require(len(dict(pairs)) == len(pairs))
    return dict(pairs)


def health(pid, lease):
    before = identity(pid, lease)
    conn = http.client.HTTPConnection(*UPSTREAM, timeout=5)
    try:
        conn.request("GET", "/health")
        response = conn.getresponse()
        require(response.status == 200)
        sizes = response.headers.get_all("Content-Length", [])
        enc = response.headers.get_all("Transfer-Encoding", [])
        require(len(sizes) + len(enc) <= 1)
        if enc:
            require(enc[0].lower() == "chunked" and response.chunked)
        if sizes:
            require(re.fullmatch("[0-9]+", sizes[0]) and int(sizes[0]) <= 65536)
        body = response.read(65537)
        require(len(body) <= 65536 and (not sizes or len(body) == int(sizes[0])))
        status = json.loads(body, object_pairs_hook=unique_fields)["status"]
        require(status == "ok" and before == identity(pid, lease))
        return json.dumps(dict(status=status, pid=before[0], gpu_uuid=before[-1],
                               lease_path=str(lease))).encode()
    finally:
        conn.close()


def end_to_end(headers):
    skip = {"connection", "proxy-connection", "keep-alive", "te", "trailer", "upgrade",
            "transfer-encoding", "proxy-authorization", "proxy-authenticate", "expect"}
    for value in headers.get_all("Connection", []):
        skip.update(token.strip().lower() for token in value.split(","))
    return [(k, v) for k, v in headers.items() if k.lower() not in skip]


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass  # no request paths or model payloads in logs

    def chunks(self, length):
        while length:
            data = self.rfile.read1(min(length, 65536))
            require(data)
            length -= len(data)
            yield data

    def chunked(self):
        while True:
            line = self.rfile.readline(8192)
            require(line.endswith(b"\r\n") and re.fullmatch(b"[0-9a-fA-F]+", line.split(b";")[0].strip()))
            size = int(line.split(b";")[0], 16)
            if not size:
                while True:
                    trailer = self.rfile.readline(8192)
                    require(trailer.endswith(b"\r\n"))
                    if trailer == b"\r\n":
                        return
            yield from self.chunks(size)
            require(self.rfile.read(2) == b"\r\n")

    def relay(self, conn):
        lengths = self.headers.get_all("Content-Length", [])
        enc = self.headers.get_all("Transfer-Encoding", [])
        require(len(lengths) + len(enc) <= 1)
        if lengths:
            require(re.fullmatch("[0-9]+", lengths[0]))
        if enc:
            require(enc[0].lower() == "chunked")
        conn.putrequest(self.command, self.path, skip_host=True, skip_accept_encoding=True)
        for key, value in end_to_end(self.headers):
            if key.lower() != "content-length":
                conn.putheader(key, value)
        if enc:
            conn.putheader("Transfer-Encoding", "chunked")
        elif lengths:
            conn.putheader("Content-Length", lengths[0])
        conn.putheader("Connection", "close")
        conn.endheaders()
        for block in self.chunked() if enc else self.chunks(int(lengths[0]) if lengths else 0):
            conn.send(b"%x\r\n" % len(block) + block + b"\r\n" if enc else block)
        if enc:
            conn.send(b"0\r\n\r\n")
        with conn.getresponse() as response:
            self.send_response_only(response.status, response.reason)
            for key, value in end_to_end(response.headers):
                if key.lower() != "content-length" or not response.chunked:
                    self.send_header(key, value)
            if response.chunked:
                self.send_header("Transfer-Encoding", "chunked")
            self.send_header("Connection", "close")
            self.end_headers()
            self.started = True
            if self.command != "HEAD":
                while block := response.read1(65536):
                    self.wfile.write(b"%x\r\n" % len(block) + block + b"\r\n" if response.chunked else block)
                if response.chunked:
                    self.wfile.write(b"0\r\n\r\n")

    def handle_request(self):
        self.close_connection = True
        self.started = False
        conn = http.client.HTTPConnection(*UPSTREAM)
        try:
            if self.command == "GET" and self.path == "/health":
                data = health(self.server.pid, self.server.lease)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.started = True
                self.wfile.write(data)
            elif self.path.startswith("/v1/"):
                self.relay(conn)
            else:
                self.send_error(404)
        except Exception:
            if not self.started:
                self.send_error(503)
        finally:
            conn.close()

    do_GET = do_POST = do_HEAD = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = handle_request


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bind", required=True)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--lease", type=Path, required=True)
    parser.add_argument("--pid", type=int, required=True)
    args = parser.parse_args()
    require(not IPv4Address(args.bind).is_unspecified and 0 < args.port <= 65535 and args.port != UPSTREAM[1])
    with ThreadingHTTPServer((args.bind, args.port), Handler) as server:
        server.pid, server.lease = args.pid, args.lease
        server.serve_forever()
