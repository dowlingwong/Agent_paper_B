"""r170: import every proof-chain entry module from the stored code root (module-level code only)."""
import importlib.util, json, sys

code = sys.argv[1]
sys.path.insert(0, code)
out = {}
for name in ("b4f_job_wrapper", "b4f_lane_settle", "b4f_lane_services_stop", "b4f_containment_watchdog",
             "b4f_injob_sentinel", "b4f_proof_launch"):
    try:
        spec = importlib.util.spec_from_file_location(f"chk_{name}", f"{code}/tools/{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out[name] = "ok"
    except BaseException as exc:  # noqa: BLE001
        out[name] = f"{type(exc).__name__}: {exc}"
print(json.dumps({"python": sys.version.split()[0], "imports": out}, sort_keys=True))
sys.exit(0 if all(v == "ok" for v in out.values()) else 1)
