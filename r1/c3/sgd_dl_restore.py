"""Paper C SGD-DL v1.1 restoration qualification. No evaluation or policy fitting.

Run on one leased card with the five official CIFAR-10 Python training batches.
Each action starts from the live epoch-five state and two independent disk loads.
A partial directory or STOP is never a successful qualification.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import math
import os
import pickle
import platform
import random
import socket
import subprocess
import time
from importlib.metadata import distributions
from pathlib import Path

import numpy as np
import torch
from torch import nn

RATES = (0.001, 0.01, 0.05)
TRAIN_MD5 = (
    "c99cafc152244af753f735de768cd75f", "d4bba439e000b95fd0a9bffe97cbabec",
    "54ebc095f3ab1f0389bbae665268c751", "634d18415352ddfa80567beed471001a",
    "482c414d41f54cd18b22e5b47cb7c3cb",
)
BATCH = 128
SCHEMA = "paperC/sgd_dl/engineering/v1"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def store(path, payload):
    """Publish a complete file exclusively. A failed operation retains its attempt."""
    tmp = path.with_suffix(path.suffix + ".partial")
    with tmp.open("xb") as f:
        f.write(payload)
        f.flush()
        os.fsync(f.fileno())
    os.link(tmp, path)
    tmp.unlink()
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def fingerprint(value):
    """Hash contents, shapes, keys and types independently of tensor storage IDs."""
    h = hashlib.sha256()

    def feed(item):
        if torch.is_tensor(item):
            x = item.detach().contiguous().cpu()
            h.update(encode(["tensor", str(x.dtype), list(x.shape)]))
            h.update(x.numpy().tobytes())
        elif isinstance(item, dict):
            h.update(encode(["dict", len(item)]))
            for key in sorted(item):
                feed(key)
                feed(item[key])
        elif isinstance(item, (list, tuple)):
            h.update(encode([type(item).__name__, len(item)]))
            for child in item:
                feed(child)
        else:
            h.update(encode(item) + b"\n")

    feed(value)
    return h.hexdigest()


def seed(root, stream, step=0):
    key = f"dac-v11/C/sgd/engineering/0/{root}/0/{stream}/{step}"
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big") & ((1 << 63) - 1)


def seeds(root):
    return {"init": seed(root, "initialization"),
            "orders": [seed(root, "epoch-order", i) for i in range(10)]}


def load_training(directory, split="train"):
    """Read exactly five allowlisted train files. Avoid dataset-wide integrity scans."""
    if split != "train":
        raise PermissionError("only the training split is accessible")
    records, labels, hashes = [], [], {}
    for i, md5 in enumerate(TRAIN_MD5, start=1):
        p = directory / f"data_batch_{i}"
        require(not p.is_symlink() and p.is_file(), f"expected regular file {p.name}")
        raw = p.read_bytes()
        require(hashlib.md5(raw, usedforsecurity=False).hexdigest() == md5, f"bad batch {i}")
        hashes[p.name] = sha(raw)
        obj = pickle.loads(raw, encoding="bytes")
        a, b = obj[b"data"], np.asarray(obj[b"labels"])
        require(a.shape == (10000, 3072) and a.dtype == np.uint8 and b.shape == (10000,)
                and np.issubdtype(b.dtype, np.integer) and np.all((b >= 0) & (b < 10)), "CIFAR format")
        records.append(a)
        labels.append(b)
    x = torch.from_numpy(np.concatenate(records).reshape(-1, 3, 32, 32))
    y = torch.from_numpy(np.concatenate(labels)).long()
    data = (x[:45000], y[:45000], x[45000:], y[45000:])
    return data, {"files": hashes, "order": list(hashes), "format": "uint8 NCHW / 255 FP32",
                  "split": [45000, 5000], "train_sha": fingerprint(data[:2]),
                  "validation_sha": fingerprint(data[2:])}


def network():
    return nn.Sequential(nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
                         nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
                         nn.Flatten(), nn.Linear(64 * 8 * 8, 10))


def configure(device):
    require(device in ("cpu", "cuda"), "unknown device")
    if device == "cuda":
        require(os.environ.get("CUBLAS_WORKSPACE_CONFIG") == ":4096:8", "CUBLAS_WORKSPACE_CONFIG")
        require(torch.cuda.device_count() == 1, "expose exactly one leased card")
    torch.set_num_threads(1)
    torch.set_default_dtype(torch.float32)
    torch.set_float32_matmul_precision("highest")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.use_deterministic_algorithms(True)


def pins(device, split, commit):
    env = {"schema": SCHEMA, "source_sha": sha(Path(__file__).read_bytes()), "commit": commit,
           "host": socket.gethostname(), "cpu": platform.processor(), "device": device,
           "python": platform.python_version(), "torch": str(torch.__version__), "numpy": np.__version__,
           "threads": torch.get_num_threads(), "deterministic": torch.are_deterministic_algorithms_enabled(),
           "precision": str(torch.get_default_dtype()), "tf32": False, "cudnn_benchmark": False,
           "workers": 0, "data": split, "batch": BATCH, "scheduler": None, "augmentation": None,
           "rates": list(RATES), "continuation": 0.01, "momentum": 0.9,
           "package_set": sorted((p.name, p.version) for p in distributions() if p.name)}
    if device == "cuda":
        prop = torch.cuda.get_device_properties(0)
        gpu_uuid = getattr(prop, "uuid", None)
        if not gpu_uuid:
            # Only the leased device has a CUDA context in this process.
            applications = subprocess.check_output(
                ["nvidia-smi", "--query-compute-apps=pid,gpu_uuid", "--format=csv,noheader"],
                text=True).splitlines()
            matches = {r.split(",")[1].strip() for r in applications
                       if r.split(",")[0].strip() == str(os.getpid())}
            require(len(matches) == 1, "cannot verify the assigned GPU UUID")
            gpu_uuid = matches.pop()
        env.update(cuda=torch.version.cuda, cudnn=torch.backends.cudnn.version(), gpu=prop.name,
                   uuid=str(gpu_uuid), driver=subprocess.check_output(
                       ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
                       text=True).splitlines()[0].strip(), workspace=os.environ["CUBLAS_WORKSPACE_CONFIG"])
    return env


def rng(device):
    name, keys, pos, gauss, cached = np.random.get_state()
    return {"python": random.getstate(), "numpy": (name, keys.tolist(), pos, gauss, cached),
            "cpu": torch.get_rng_state(), "cuda": torch.cuda.get_rng_state() if device == "cuda" else None}


def reset_rng(saved):
    random.setstate(saved["python"])
    name, keys, pos, gauss, cached = saved["numpy"]
    np.random.set_state((name, np.asarray(keys, dtype=np.uint32), pos, gauss, cached))
    torch.set_rng_state(saved["cpu"])
    if saved["cuda"] is not None:
        torch.cuda.set_rng_state(saved["cuda"])


def initialize(factory, device, rate):
    model = factory().to(device)
    opt = torch.optim.SGD(model.parameters(), lr=rate, momentum=0.9, dampening=0,
                          weight_decay=0, nesterov=False, foreach=False, fused=False)
    return model, opt


def snapshot(model, opt, device, meta):
    require(all(p.grad is None for p in model.parameters()), "unconsumed gradients")
    return {"model": model.state_dict(), "optimizer": opt.state_dict(), "rng": rng(device),
            "modes": [m.training for m in model.modules()], "meta": meta}


def save_checkpoint(folder, state):
    stream = io.BytesIO()
    torch.save(state, stream)
    blob = stream.getvalue()
    meta = state["meta"]
    receipt = {"schema": SCHEMA, "sha256": sha(blob), "state": fingerprint(state),
               "parts": {k: fingerprint(v) for k, v in state.items()},
               "orders": fingerprint(meta["orders"]), "config": meta["config"],
               "root": meta["root"], "prefix": meta["prefix"], "seeds": meta["seeds"]}
    store(folder / "checkpoint.pt", blob)
    store(folder / "manifest.json", encode(receipt))
    return receipt


def read_checkpoint(folder, expected):
    require((folder / "manifest.json").read_bytes() == encode(expected), "manifest mismatch")
    blob = (folder / "checkpoint.pt").read_bytes()
    require(sha(blob) == expected["sha256"], "checkpoint digest mismatch")
    state = torch.load(io.BytesIO(blob), map_location="cpu", weights_only=True)
    require(fingerprint(state) == expected["state"], "checkpoint state mismatch")
    return state


def restore(state, factory, device, expected):
    meta = state["meta"]
    require(meta["prefix"] == RATES[meta["root"] % 2] and meta["epoch"] == 5
            and meta["config"] == expected["config"] and meta["seeds"] == seeds(meta["root"]),
            "invalid prefix or configuration")
    model, opt = initialize(factory, device, meta["prefix"])
    model.load_state_dict(state["model"], strict=True)
    opt.load_state_dict(state["optimizer"])
    for mod, mode in zip(model.modules(), state["modes"], strict=True):
        mod.train(mode)
    reset_rng(state["rng"])
    require(fingerprint(snapshot(model, opt, device, meta)) == expected["state"], "pre-action mismatch")
    return model, opt, meta


def validation(model, x, y, device):
    before = fingerprint(rng(device))
    model.eval()
    with torch.no_grad():
        losses = torch.cat([nn.functional.cross_entropy(model(x[i:i+BATCH]), y[i:i+BATCH],
                                                        reduction="none")
                            for i in range(0, len(x), BATCH)])
    model.train()
    require(fingerprint(rng(device)) == before, "validation advanced an RNG")
    require(torch.isfinite(losses).all().item(), "nonfinite validation")
    return losses.double().mean().item(), fingerprint(losses)


def check_finite(tensors, message):
    require(torch.stack([torch.isfinite(t).all() for t in tensors]).all().item(), message)


def epoch(model, opt, data, order, device, number, rate):
    """Stop rather than assign any scientific outcome during engineering."""
    x, y, vx, vy = data
    opt.param_groups[0]["lr"] = rate
    losses = []
    idx = order.to(device=device, dtype=torch.long)
    bounds = []
    for i in range(0, len(order), BATCH):
        ids = idx[i:i+BATCH]
        xx, yy = x.index_select(0, ids), y.index_select(0, ids)
        if i == 0:
            first = fingerprint((xx, yy))
        per_example = nn.functional.cross_entropy(model(xx), yy, reduction="none")
        loss = per_example.mean()
        check_finite([per_example, loss], "nonfinite training loss")
        loss.backward()
        check_finite([p.grad for p in model.parameters()], "nonfinite gradient")
        opt.step()
        with torch.no_grad():
            check_finite([*model.parameters(), *(s["momentum_buffer"] for s in opt.state.values())],
                         "nonfinite optimizer state")
        opt.zero_grad(set_to_none=True)
        losses.append(loss.item())
        bounds.append(len(ids))
    train = math.fsum(n * loss for n, loss in zip(bounds, losses)) / len(order)
    val, val_sha = validation(model, vx, vy, device)
    require(max(train, val) < 20, f"divergence at epoch {number}: train={train}, validation={val}")
    return {"epoch": number, "rate": rate, "train": train, "val": val, "val_sha": val_sha,
            "batches": bounds, "losses": losses, "order": fingerprint(order), "first": first,
            "steps": number * len(bounds), "validations": number, "rng": fingerprint(rng(device)),
            "model": fingerprint(model.state_dict()), "optimizer": fingerprint(opt.state_dict())}


def norm(items):
    return math.sqrt(math.fsum(t.detach().double().square().sum().item() for t in items))


def run_root(folder, root, data, device, config, factory=network):
    require(root in (0, 1), "only engineering roots 0 and 1 are enabled")
    folder.mkdir()
    t0 = time.monotonic()
    keys = seeds(root)
    prefix = RATES[root % 2]
    random.seed(keys["init"])
    np.random.seed(keys["init"] & 0xFFFFFFFF)
    torch.manual_seed(keys["init"])
    model, opt = initialize(factory, device, prefix)
    init = fingerprint(model.state_dict())
    orders = [torch.randperm(len(data[0]), generator=torch.Generator().manual_seed(k),
                             dtype=torch.int32) for k in keys["orders"]]
    history = []
    for i in range(5):
        history.append(epoch(model, opt, data, orders[i], device, i+1, prefix))
        store(folder / f"prefix-{i+1}.json", encode(history[-1]))
    meta = {"config": config, "root": root, "prefix": prefix, "p": root % 2, "epoch": 5,
            "init": init, "seeds": keys, "numpy_seed": keys["init"] & 0xFFFFFFFF,
            "history": history, "orders": orders, "validation_order": torch.arange(len(data[2])),
            "last_two_losses": [[e["train"], e["val"]] for e in history[-2:]],
            "weights_norm": norm(model.parameters()),
            "momentum_norm": norm(s["momentum_buffer"] for s in opt.state.values()),
            "steps": history[-1]["steps"], "validations": 5, "next_epoch": 6, "remaining": 5,
            "batch_position": 0, "grads_zeroed": True, "loader_rng": None,
            "scheduler": None, "augmentation": None, "continuation": [0.01] * 4}
    live = snapshot(model, opt, device, meta)
    receipt = save_checkpoint(folder, live)
    runs = []
    units = 5
    times = []
    for action, rate in enumerate(RATES):
        reference = []
        for rep in range(3):
            dst = folder / f"action-{action}-rep-{rep}"
            dst.mkdir()
            if rep == 0:
                # The reference is a deep copy of the running pair, never a disk restore.
                m, o = copy.deepcopy((model, opt))
                branch = copy.deepcopy(meta)
                reset_rng(live["rng"])
                require(fingerprint(snapshot(m, o, device, branch)) == receipt["state"],
                        "live fork is not identical to checkpoint")
            else:
                m, o, branch = restore(read_checkpoint(folder, receipt), factory, device, receipt)
            for i, lr in enumerate([rate] + branch["continuation"]):
                started = time.monotonic()
                trace = epoch(m, o, data, branch["orders"][5+i], device, 6+i, lr)
                times.append(time.monotonic()-started)
                units += 1
                store(dst / f"epoch-{6+i}.json", encode(trace))
                if rep == 0:
                    reference.append(trace)
                else:
                    for key in reference[i]:
                        require(encode(trace[key]) == encode(reference[i][key]),
                                f"mismatch {dst.name}, epoch {6+i}, {key}")
            require(fingerprint(live) == receipt["state"], "sibling state changed")
            runs.append({"action": rate, "replicate": rep, "trace_sha": sha(encode(reference))})
            del m, o, branch
    read_checkpoint(folder, receipt)
    require(units == 50 and len(runs) == 9, "incomplete engineering root")
    result = {"root": root, "prefix": prefix, "runs": runs, "epoch_units": units, "branch_epoch_s": times,
              "elapsed_s": time.monotonic()-t0, "manifest_sha": sha(encode(receipt))}
    store(folder / "complete.json", encode(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--commit", required=True, help="full deployed commit, verified by launcher")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cuda")
    args = parser.parse_args()
    require(len(args.commit) == 40 and all(c in "0123456789abcdef" for c in args.commit), "commit")
    args.out.mkdir(exist_ok=False)
    t0 = time.monotonic()
    try:
        configure(args.device)
        try:
            load_training(args.train_dir, "test")
        except PermissionError:
            pass
        else:
            raise ValueError("test split is accessible")
        data, split = load_training(args.train_dir)
        env = pins(args.device, split, args.commit)
        env["seeds"] = [seeds(i) for i in range(2)]
        used = [k for s in env["seeds"] for k in [s["init"], *s["orders"]]]
        require(len(set(used)) == len(used), "engineering seed collision")
        store(args.out / "config.json", encode(env))
        data = tuple(t.to(args.device, dtype=torch.float32).div_(255) if i % 2 == 0
                     else t.to(args.device) for i, t in enumerate(data))
        results = [run_root(args.out / f"root-{i}", i, data, args.device, sha(encode(env)))
                   for i in range(2)]
        result = {"status": "PASS", "purpose": "engineering_only", "schema": SCHEMA,
                  "roots": results, "config_sha": sha(encode(env)), "epoch_units": 100,
                  "test_access_denied": True, "elapsed_s": time.monotonic()-t0,
                  "gpu_peak_bytes": torch.cuda.max_memory_allocated() if args.device == "cuda" else 0}
        store(args.out / "PASS.json", encode(result))
        print("PASS", result["epoch_units"], "epoch units", result["elapsed_s"], "s")
    except Exception as exc:
        store(args.out / "STOP.json", encode({"status": "STOP", "reason": str(exc),
                                              "elapsed_s": time.monotonic()-t0}))
        raise


if __name__ == "__main__":
    main()
