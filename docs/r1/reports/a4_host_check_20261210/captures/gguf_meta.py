#!/usr/bin/env python3
"""Read-only GGUF v3 metadata parser: print selected metadata as JSON.

No tensor data is read. Only the header and the key/value metadata are parsed.
"""
import hashlib
import json
import struct
import sys

PATH = "/data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf"

SIZES = {
    0: 1,   # uint8
    1: 1,   # int8
    2: 2,   # uint16
    3: 2,   # int16
    4: 4,   # uint32
    5: 4,   # int32
    6: 4,   # float32
    7: 1,   # bool
    8: None,  # string
    9: None,  # array
    10: 8,  # uint64
    11: 8,  # int64
    12: 8,  # float64
}


def read_exact(f, n):
    b = f.read(n)
    if len(b) != n:
        raise EOFError(f"short read: wanted {n}, got {len(b)}")
    return b


def read_u32(f):
    return struct.unpack("<I", read_exact(f, 4))[0]


def read_u64(f):
    return struct.unpack("<Q", read_exact(f, 8))[0]


def read_str(f):
    n = read_u64(f)
    if n > 1 << 30:
        raise ValueError(f"implausible string length {n}")
    return read_exact(f, n)


def skip_value(f, typ):
    if typ == 8:
        read_str(f)
    elif typ == 9:
        etyp = read_u32(f)
        n = read_u64(f)
        if etyp == 8:
            for _ in range(n):
                read_str(f)
        else:
            size = SIZES.get(etyp)
            if size is None:
                raise ValueError(f"unsupported array element type {etyp}")
            f.seek(size * n, 1)
    else:
        size = SIZES.get(typ)
        if size is None:
            raise ValueError(f"unsupported value type {typ}")
        f.seek(size, 1)


def main():
    with open(PATH, "rb") as f:
        magic = read_exact(f, 4)
        if magic != b"GGUF":
            raise SystemExit(f"bad magic {magic!r}")
        version = read_u32(f)
        tensor_count = read_u64(f)
        kv_count = read_u64(f)
        found = {}
        wanted = {"tokenizer.chat_template", "general.name", "general.architecture"}
        for _ in range(kv_count):
            key = read_str(f).decode("utf-8", "replace")
            typ = read_u32(f)
            if key in wanted and typ == 8:
                val = read_str(f)
                found[key] = val
            else:
                skip_value(f, typ)
        out = {
            "path": PATH,
            "magic": magic.decode(),
            "version": version,
            "tensor_count": tensor_count,
            "metadata_kv_count": kv_count,
        }
        if "tokenizer.chat_template" in found:
            b = found["tokenizer.chat_template"]
            out["tokenizer.chat_template"] = {
                "bytes": len(b),
                "sha256": hashlib.sha256(b).hexdigest(),
                "first_line": b.split(b"\n", 1)[0].decode("utf-8", "replace"),
                "last_32_bytes_hex": b[-32:].hex(),
            }
        out["general.name"] = found.get("general.name", "").decode("utf-8", "replace")
        out["general.architecture"] = found.get("general.architecture", "").decode("utf-8", "replace")
        print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
