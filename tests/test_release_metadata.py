import ast
from hashlib import sha256
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("name", ["tender_rank"])
def test_metadata_matches_packaged_source_and_public_schema(name):
    record = json.loads((ROOT / "deployment_info.json").read_text())[name]
    source = (ROOT / record["file"]).read_bytes()
    assert record["chain_id"] == 61999
    assert record["status"] == "FINALIZED"
    assert record["execution"] == "SUCCESS"
    assert record["source_sha256"] == sha256(source).hexdigest()
    assert record["source_bytes"] == len(source)

    schema = json.loads((ROOT / "verification" / f"{name}_schema.json").read_text())
    contract, = [node for node in ast.parse(source).body
                 if isinstance(node, ast.ClassDef)]
    methods = {
        node.name: ast.unparse(node.decorator_list[0])
        for node in contract.body
        if isinstance(node, ast.FunctionDef) and node.decorator_list
    }
    assert schema["ctor"] == {"params": [], "kwparams": {}}
    assert set(methods) == schema["methods"].keys()
    assert record["method_count"] == len(methods)
    for name, decorator in methods.items():
        assert schema["methods"][name]["readonly"] == (decorator == "gl.public.view")
