"""Check actual plan arguments against committed metadata without invoking staging."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

from r1.c3 import arms_freeze, d3_gate_output as gate


ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "docs/r1/proposals/C3_GATE_C1_READ_EXECUTION_PLAN_20261212.md"
# Independent host paths. The test receipts bind proposal bytes, not mount points.
PATHS = {
    "sweep1": ("/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table",
               "/work/dwong/s2_release_20261123/release_sweep1_traindev"),
    "sweep2": ("/work/dwong/s2_audit_20261122/table",
               "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2"),
    "g5": ("/ceph/dwong/paperb_t1_release_20261206/table",
           "/ceph/dwong/paperb_t1_release_20261206/release"),
}


def test_gate_template_paths_and_committed_pins():
    plan = PLAN.read_text()
    script = plan.split("### 3.3 Staging call template", 1)[1].split("<<'PY'\n", 1)[1].split("\nPY\n", 1)[0]
    tree = ast.parse(script)
    call = tree.body[-1].value
    assert ast.unparse(call.func) == "d3_gate_output.stage_inputs"
    assert not call.args and {kw.arg: ast.unparse(kw.value) for kw in call.keywords} == {
        key: key for key in ("table_dirs", "release_roots", "receipt_pins", "prediction_files")}
    assignments = {stmt.targets[0].id: stmt.value for stmt in tree.body if isinstance(stmt, ast.Assign)}
    tables = ast.literal_eval(assignments["table_dirs"])
    roots = ast.literal_eval(assignments["release_roots"])
    pins = assignments["receipt_pins"]
    assert isinstance(pins, ast.Dict)
    host = {ast.literal_eval(k): dict(zip(map(ast.literal_eval, v.keys), v.values))
            for k, v in zip(pins.keys, pins.values)}
    record = (ROOT / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md").read_bytes()
    assert hashlib.sha256(record).hexdigest() == "4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178"
    frozen = arms_freeze.parse_record(record.decode())
    assert set(host) == set(tables) == set(roots) == set(PATHS) == set(gate.RECEIPT_PINS)
    inventory = (ROOT / "docs/r1/reports/gate_template_20261213/deepthought-hashes.txt").read_bytes()
    assert hashlib.sha256(inventory).hexdigest() == "bbb5cfe841bbce879663a35c4caecad54c324e3c74a184685e0532710d1ddc0d"
    hashes = {}
    for line in inventory.decode().splitlines():
        if line.startswith("=== /"):
            directory = line.split()[1]
            hashes[directory] = {}
        elif line.startswith("SHA256 "):
            _, name, digest, *_ = line.split()
            hashes[directory][name] = digest
    for source, (table, root) in PATHS.items():
        assert (tables[source], roots[source]) == (table, root)
        assert f"`{table}`" in plan.split("### 3.3 Staging call template")[0]
        expr = host[source]["path"]
        assert ast.unparse(expr) == f"release_roots['{source}'] + '/{source}/test/RECEIPT.json'"
        copy = gate.RECEIPT_PINS[source]
        raw = (ROOT / copy["path"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == copy["sha256"] == ast.literal_eval(host[source]["sha256"])
        receipt = json.loads(raw)
        assert (receipt["source"], receipt["stage"]) == (source, "test")
        observed = hashes[tables[source]]
        assert observed["proposals.jsonl"] == receipt["inputs"]["proposals_sha256"]
        assert observed["build.json"] == receipt["integrity"]["completion"]["build_sha256"]
        if source != "g5":
            assert observed["configs.json"] == receipt["integrity"]["completion"]["configs_sha256"]
        binding = frozen["label_tables"][source]
        assert gate.TRAINDEV_PINS[source] == binding["receipt_sha256"]
        assert receipt["inputs"]["proposals_sha256"] == binding["proposals_sha256"]
        assert receipt["inputs"]["label_block_sha256"] == binding["label_block_sha256"]
    sweep1 = frozen["feature_tables"]["sweep1"]
    assert sweep1["sealed_proposals_sha256"] == frozen["label_tables"]["sweep1"]["proposals_sha256"]
    assert sweep1["arms_proposals_sha256"] != (
        frozen["label_tables"]["sweep1"]["proposals_sha256"])


def test_attempt_commands_parse_without_execution():
    plan = PLAN.read_text()
    for op in ("capture primary", "capture dup_secondary", "capture wdbc_sensitivity", "utility"):
        assert f'`"$PY" -m r1.c3.d3_gate_output {op}`' in plan
    script = plan.split("One operator and one shared attempt record.", 1)[1].split("```bash\n", 1)[1].split("```", 1)[0]
    subprocess.run(["bash", "-n"], input=script, text=True, check=True)
    ast.parse(script.split("<<'PY'\n", 1)[1].split("\nPY\n", 1)[0])
    assert script.index('open("x"') < script.index("git clone") < script.index("git push --dry-run")
    assert hashlib.sha256(Path(gate.__file__).read_bytes()).hexdigest() in script
