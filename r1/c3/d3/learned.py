"""Load only the forecast artifacts pinned by the D.3b arms-frozen record.

Engineering entry points for the G1 wrapper and sidecar. The deployment
caller supplies the published record SHA-256 from its signed authorization.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

from r1.c3 import arms_freeze
from r1.c3.analysis_guard import refuse_sealed
from r1.c3.arms import LGBMPrior
from r1.c3.prior_model import TableArmPrior
from r1.c3.serve import Pin, PinError, TorchLoraLoader, sha256_file
from r1.c3.train.metrics import apply_temperature


def _path(root: Path, relative: str) -> Path:
    path = root / relative
    refuse_sealed(path)
    arms_freeze.refuse_input_path(path)
    if Path(relative).is_absolute() or not path.resolve().is_relative_to(root.resolve()):
        raise PinError(f"artifact path is outside its root: {relative}")
    return path


def _match(actual: str, expected: str, what: str) -> None:
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected) or actual != expected:
        raise PinError(f"{what} does not match its frozen SHA-256")


def _file(root: Path, entry: dict) -> Path:
    path = _path(root, entry["path"])
    _match(sha256_file(path), entry["sha256"], path.name)
    return path


def _record(path: Path, expected_sha256: str) -> dict:
    refuse_sealed(path)
    arms_freeze.refuse_input_path(path)
    data = path.read_bytes()
    _match(hashlib.sha256(data).hexdigest(), expected_sha256, "arms-frozen record")
    record = arms_freeze.parse_record(data.decode())
    if record.get("schema") != arms_freeze.RECORD_SCHEMA:
        raise PinError("unsupported arms-frozen record schema")
    return record["arms"]


def _temperature(data: dict) -> float:
    value = data.get("temperature")
    if type(value) not in (int, float) or not (math.isfinite(value) and value > 0):
        raise PinError("the frozen temperature must be a finite positive number")
    return float(value)


class _CalibratedA3(LGBMPrior):
    def predict(self, rows):
        return arms_freeze.apply_calibration(super().predict(rows), rows, self.calibration)


class FrozenA3Prior(TableArmPrior):
    """The D.3b prior identity covers both A3's booster and calibration."""

    def __init__(self, arm: _CalibratedA3, entry: dict) -> None:
        super().__init__(arm, "A3")
        self.digest = hashlib.sha256(
            bytes.fromhex(entry["checkpoint"]["sha256"]) + bytes.fromhex(entry["calibration"]["sha256"])
        ).hexdigest()


def load_a3(record_path: Path, record_sha256: str, artifacts: Path, *, booster_loader=None) -> FrozenA3Prior:
    """Load the frozen booster and reuse the non-inert temperature used at freeze."""
    entry = _record(record_path, record_sha256)["A3"]
    checkpoint = _file(artifacts, entry["checkpoint"])
    calibration = json.loads(_file(artifacts, entry["calibration"]).read_bytes())
    if entry.get("calibration_mode") != "temperature" or calibration.get("mode") != "temperature":
        raise PinError("D.3b A3 needs the frozen non-inert temperature")
    _temperature(calibration)
    if booster_loader is None:
        from lightgbm import Booster

        booster_loader = Booster
    arm = _CalibratedA3()
    arm.model = booster_loader(model_file=str(checkpoint))
    arm.calibration = calibration
    return FrozenA3Prior(arm, entry)


class FrozenA5Pin(Pin):
    """A5 health identity covers the model configuration and all frozen file hashes."""

    @property
    def digest(self) -> str:
        model = {k: v for k, v in self.model.items() if k != "base_path"}
        return hashlib.sha256(json.dumps([super().digest, model], sort_keys=True).encode()).hexdigest()

    def verify(self) -> None:
        base = Path(self.model["base_path"]).resolve()
        refuse_sealed(base)
        expected = {f"base/{path.name}": path.resolve() for path in base.iterdir()}
        actual = {key: Path(value["path"]).resolve() for key, value in self.files.items() if key.startswith("base/")}
        if not expected or expected != actual:
            raise PinError("A5 model base path differs from the frozen base file pins")
        super().verify()


def bind_a5(record_path: Path, record_sha256: str, artifacts: Path, *,
            base: Path, host_config: Path) -> FrozenA5Pin:
    """Bind the selected P.4 checkpoint, base, tokenizer and calibration before serving."""
    import yaml

    entry = _record(record_path, record_sha256)["A5"]
    p4_path = _file(artifacts, entry["p4_arm_pin"])
    p4 = json.loads(p4_path.read_bytes())
    run = arms_freeze.a5_pin_binding(entry, artifacts)
    checkpoint = _path(artifacts, entry["checkpoint"]["path"])
    if not checkpoint.is_dir() or checkpoint.is_symlink():
        raise PinError("A5 checkpoint must be a directory")
    for path in checkpoint.rglob("*"):
        if path.is_symlink():
            raise PinError("A5 checkpoint contains a symlink")
        refuse_sealed(path)
        arms_freeze.refuse_input_path(path)
    _match(arms_freeze.tree_sha256(checkpoint), entry["checkpoint"]["sha256"], "A5 checkpoint tree")
    calibration = _file(artifacts, entry["calibration"])
    manifest = checkpoint / "manifest.json"
    _match(sha256_file(manifest), run["best_manifest"]["sha256"], "A5 manifest")
    record = json.loads(manifest.read_bytes())
    refuse_sealed(host_config)
    _match(sha256_file(host_config), p4["host_config_sha256"], "A5 host config")
    host = json.loads(host_config.read_bytes())
    selected = host["bases"][p4["arm"]]
    family = selected["family"]
    if record["family"] != family or any(selected.get(k) != v for k, v in p4["base"].items()):
        raise PinError("A5 model configuration disagrees with the frozen P.4 arm")
    if family == "kev" and record.get("pointer_temperature") != 1.0:
        raise PinError("A5 Kev checkpoint must carry unit native temperature before E5 calibration")
    registry = yaml.safe_load(Path(__file__).parents[1].joinpath("train/registry.yaml").read_text())["models"]
    matches = [(key, item) for key, item in registry.items()
               if (item["repo"], item["revision"]) == (selected["base_repo"], selected["base_revision"])]
    if len(matches) != 1:
        raise PinError("A5 base must match one pinned registry model")
    key, item = matches[0]
    refuse_sealed(base)
    base_pins = {name: pin["sha256"] for name, pin in item["files"].items()}
    if not {"config.json", "tokenizer.json", "tokenizer_config.json"} <= base_pins.keys():
        raise PinError("A5 base registry is missing model/tokenizer configuration")
    staged = {name[len(key) + 1:]: digest for name, digest in p4["staged_weights_sha256"].items()
              if name.startswith(f"{key}/")}
    if base_pins != staged or set(base_pins) != {path.name for path in base.iterdir()}:
        raise PinError("A5 base files differ from the frozen P.4 staging record")
    files = {f"base/{name}": {"path": str(_path(base, name)), "sha256": digest}
             for name, digest in base_pins.items()}
    files.update({
        "adapter": {"path": str(checkpoint / "adapter/adapter_model.safetensors"),
                    "sha256": record["files"]["adapter/adapter_model.safetensors"]},
        "head": {"path": str(checkpoint / "heads.safetensors"), "sha256": record["files"]["heads.safetensors"]},
        "manifest": {"path": str(manifest), "sha256": run["best_manifest"]["sha256"]},
        "calibration": {"path": str(calibration), "sha256": entry["calibration"]["sha256"]},
        "p4_arm_pin": {"path": str(p4_path), "sha256": entry["p4_arm_pin"]["sha256"]},
        "arms_frozen": {"path": str(record_path), "sha256": record_sha256},
        "host_config": {"path": str(host_config), "sha256": p4["host_config_sha256"]},
    })
    model = {"family": family, "base_path": str(base), "head_form": record["head_form"],
             "dtype": host["gpu"]["dtype"]}
    if family == "kev":
        model["attn"] = "sdpa"
    pin = FrozenA5Pin("A5", f"{selected['base_repo']}@{selected['base_revision']}", files, model)
    pin.verify()
    return pin


class FrozenA5Loader(TorchLoraLoader):
    """Serve SFT logits with the E5 temperature applied once, in BIN_OPTIONS order."""

    PIN_KEYS = (*TorchLoraLoader.PIN_KEYS, "calibration", "arms_frozen", "p4_arm_pin", "host_config")

    def _probabilities(self, pin: Pin, torch):
        if not isinstance(pin, FrozenA5Pin):
            raise PinError("A5 serving requires a bound frozen deployment pin")
        temperature = _temperature(json.loads(Path(pin.files["calibration"]["path"]).read_bytes()))
        return lambda logits: apply_temperature(logits.cpu().numpy(), temperature).tolist()


def check_deployment_prior(deployment: dict, arm: str, prior: FrozenA3Prior | FrozenA5Pin) -> None:
    """Match the loaded primary prior to the implementation fields of the deployment."""
    if arm == "A3":
        pins = deployment["a3"]
        checkpoint, calibration = (pins[name]["sha256"] for name in ("checkpoint", "calibration"))
        for digest in (checkpoint, calibration):
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise PinError("D.3b deployment A3 needs separate booster and calibration SHA-256 pins")
        digest = hashlib.sha256(bytes.fromhex(checkpoint) + bytes.fromhex(calibration)).hexdigest()
        _match(prior.digest, digest, "D.3b deployment A3 booster and calibration")
    else:
        pins = deployment["a5"]
        expected = {
            "adapter": pins["adapter_file_sha256"],
            "head": pins["heads_file_sha256"],
            "manifest": pins["best_manifest_sha256"],
            "calibration": pins["calibration"]["sha256"],
            "p4_arm_pin": pins["p4_arm_pin"]["sha256"],
            "host_config": pins["host_config_sha256"],
        }
        for name, digest in expected.items():
            _match(prior.files[name]["sha256"], digest, f"D.3b deployment A5 {name}")


def preflight(argv: list[str]) -> int:
    """Bind staged artifacts and construct the G1 controller, without running a campaign."""
    import argparse

    from r1.c3.d3 import adapter
    from r1.c3.d3_verify_namespaces import check_verify_namespaces

    parser = argparse.ArgumentParser(description=preflight.__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--record", required=True, type=Path)
    parser.add_argument("--deployment", type=Path, help="verify finalized deployment artifact bindings")
    parser.add_argument("--deployment-sha256")
    parser.add_argument("--record-sha256", required=True)
    parser.add_argument("--artifacts", required=True, type=Path)
    parser.add_argument("--arm", required=True, choices=("A3", "A5"))
    parser.add_argument("--node", required=True, choices=adapter.D3_NODES)
    parser.add_argument("--base", type=Path)
    parser.add_argument("--host-config", type=Path)
    parser.add_argument("--sidecar-url")
    args = parser.parse_args(argv)
    if (args.deployment is None) != (args.deployment_sha256 is None):
        parser.error("--deployment and --deployment-sha256 are required together")
    a5_fields = (args.base, args.host_config, args.sidecar_url)
    if (args.arm == "A5" and not all(a5_fields)) or (args.arm == "A3" and any(a5_fields)):
        parser.error("--base, --host-config and --sidecar-url are required together for A5 only")
    try:
        refuse_sealed(args.manifest)
        arms_freeze.refuse_input_path(args.manifest)
        manifest = adapter.load_manifest(args.manifest)
        if manifest.stage != "b" or args.arm not in manifest.arms:
            raise PinError("expected a D.3b manifest declaring this arm")
        deployment = None
        if args.deployment is not None:
            refuse_sealed(args.deployment)
            arms_freeze.refuse_input_path(args.deployment)
            data = args.deployment.read_bytes()
            _match(hashlib.sha256(data).hexdigest(), args.deployment_sha256, "D.3b deployment")
            deployment = json.loads(data)
            _match(args.record_sha256, deployment["arms_frozen_sha256"], "D.3b deployment freeze")
            _match(sha256_file(args.manifest), deployment["campaign_manifest"]["sha256"],
                   "D.3b deployment campaign manifest")
            if deployment.get("a6_entered") is not False or tuple(manifest.arms) != ("A3", "A5"):
                raise PinError("this D.3b deployment is the two-arm A3/A5 stage")
        paths = (args.record, args.record_sha256, args.artifacts)
        if args.arm == "A3":
            prior = load_a3(*paths)
        else:
            prior = bind_a5(*paths, base=args.base, host_config=args.host_config)
        if deployment is not None:
            check_deployment_prior(deployment, args.arm, prior)
        constants = adapter.load_constants(manifest)
        node = adapter.load_registered_node(args.node, repo_root=adapter.HARNESS)
        ctx = adapter.node_context(args.node, adapter.HARNESS / "nodes" / args.node, node, constants)
        entry = adapter.LearnedArm(args.arm, prior, sidecar_url=args.sidecar_url)
        controller = adapter.build_controller(args.arm, ctx, constants, learned={args.arm: entry})
        seeds = check_verify_namespaces()
    except (ValueError, OSError, KeyError, RuntimeError, ImportError) as exc:
        parser.exit(2, f"STOP: {exc}\n")
    print(json.dumps({"label": "ENGINEERING_ONLY", "arm": args.arm, "node": args.node,
                      "digest": controller.prior.digest, "record_sha256": args.record_sha256,
                      "verify_seeds": seeds}, sort_keys=True))
    return 0


def check_sidecar_runtime(runtime):
    """Refuse an interpreter or package version outside the recorded P.4 stack."""
    from importlib.metadata import PackageNotFoundError, version
    import sys

    if (sys.executable != runtime["python"]
            or ".".join(map(str, sys.version_info[:3])) != runtime["python_version"]):
        raise PinError("A5 sidecar interpreter path or version differs from P.4")
    _match(sha256_file(sys.executable), runtime["interpreter_sha256"], "P.4 sidecar interpreter")
    try:
        for package in ("torch", "transformers"):
            if version(package) != runtime[package]:
                raise PinError(f"A5 sidecar {package} differs from P.4")
    except PackageNotFoundError as exc:
        raise PinError("A5 sidecar is missing a pinned P.4 package") from exc


def serve_a5(argv=None):
    """Run the exact-bound A5 service in the P.4 sidecar interpreter."""
    import argparse
    import os
    from urllib.parse import urlsplit

    from r1.c3.d3 import job_gpu
    from r1.c3.d3.endpoint_guard import HostProbe
    from r1.c3.serve import Sidecar

    ap = argparse.ArgumentParser(description=serve_a5.__doc__)
    for arg in ("manifest", "record", "artifacts", "base", "host-config"):
        ap.add_argument(f"--{arg}", type=Path, required=True)
    for arg in ("manifest-sha256", "record-sha256", "lease", "gpu-uuid"):
        ap.add_argument(f"--{arg}", required=True)
    ap.add_argument("--engineering-metrics", type=Path, help="write synthetic smoke forecast timing and prompt hashes")
    args = ap.parse_args(argv)
    sidecar = None
    try:
        refuse_sealed(args.manifest)
        arms_freeze.refuse_input_path(args.manifest)
        raw = args.manifest.read_bytes()
        _match(hashlib.sha256(raw).hexdigest(), args.manifest_sha256, "D.3b sidecar manifest")
        manifest = json.loads(raw)
        if (manifest["schema"] != "r1_d3_campaign_manifest/v1" or manifest["stage"] != "b"
                or manifest["arms"] != ["A3", "A5"]):
            raise PinError("A5 service needs the two-arm D.3b manifest")
        route = manifest["route"]
        endpoint = urlsplit(route["sidecar_url"])
        if not endpoint.port or route["sidecar_url"] != f"http://127.0.0.1:{endpoint.port}":
            raise PinError("A5 service requires the D.3b loopback endpoint")
        check_sidecar_runtime(route["sidecar_runtime"])
        probe = HostProbe(ss_bin="ss", nvidia_smi_bin="nvidia-smi", proc_root="/proc")
        job_gpu.check_cpu_binding(route)
        job_gpu.leased_environment(args.lease, args.gpu_uuid, probe=probe)
        if (os.environ.get("CUDA_VISIBLE_DEVICES") != args.gpu_uuid
                or os.environ.get("PYTHONPATH") != str(Path(__file__).resolve().parents[3])):
            raise PinError("A5 must start with the lease UUID and the explicit paper checkout PYTHONPATH")
        pin = bind_a5(args.record, args.record_sha256, args.artifacts, base=args.base,
                      host_config=args.host_config)
        import torch

        loader = FrozenA5Loader()
        if args.engineering_metrics is not None:
            from r1.c3.d3.d3b_smoke_reference import MeasuredLoader, modules

            loader = MeasuredLoader(loader, args.engineering_metrics)
        sidecar = Sidecar(pin, loader)
        url = sidecar.start(endpoint.hostname, endpoint.port)
        receipt = {"url": url, "pid": os.getpid(), "digest": sidecar.digest,
                   "sidecar_runtime": route["sidecar_runtime"], "torch_num_threads": torch.get_num_threads()}
        if args.engineering_metrics is not None:
            receipt["engineering_runtime"] = {"cuda": torch.version.cuda,
                                              "modules": modules(("torch", "transformers", "tokenizers", "huggingface_hub"))}
        print(json.dumps(receipt, sort_keys=True), flush=True)
        sidecar.thread.join()
    except KeyboardInterrupt:
        return 0
    except (ValueError, KeyError, TypeError, OSError, RuntimeError) as exc:
        ap.exit(2, f"STOP: {exc}\n")
    finally:
        if sidecar is not None:
            sidecar.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(serve_a5())
