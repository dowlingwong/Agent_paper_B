"""Read-only environment probe for the D.3b campaign-package proposal.

Run with each candidate interpreter.  It prints versions and module origins; it
does not import a model, read a label, or write anything outside stdout.
"""
import importlib
import importlib.metadata as md
import json
import sys

MODULES = (
    "torch", "transformers", "tokenizers", "huggingface_hub", "safetensors",
    "lightgbm", "peft", "accelerate", "numpy", "scipy", "sklearn", "pandas",
    "langchain_openai", "openai", "httpx",
)
out = {"python": sys.version.split()[0], "executable": sys.executable, "modules": {}}
for name in MODULES:
    try:
        mod = importlib.import_module(name)
        dist = None
        try:
            dist = md.distribution(name.replace("_", "-")).version
        except md.PackageNotFoundError:
            pass
        out["modules"][name] = {
            "version": getattr(mod, "__version__", "?"),
            "distribution_version": dist,
            "file": getattr(mod, "__file__", "?"),
        }
    except Exception as exc:  # noqa: BLE001
        out["modules"][name] = {"error": repr(exc)}
print(json.dumps(out, indent=1, sort_keys=True))
