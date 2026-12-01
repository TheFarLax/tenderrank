from datetime import datetime, timezone
import json

import pytest


START = 1_800_000_000


@pytest.fixture
def deploy(direct_deploy, direct_vm):
    direct_vm.check_pickling = True
    direct_vm.warp(datetime.fromtimestamp(START, timezone.utc).isoformat())

    def deploy_contract(name):
        return direct_deploy(f"contracts/{name}.py", sdk_version="v0.2.16")

    return deploy_contract


@pytest.fixture
def warp(direct_vm):
    def move_to(seconds):
        direct_vm.warp(datetime.fromtimestamp(seconds, timezone.utc).isoformat())
    return move_to


@pytest.fixture
def model(direct_vm):
    def mock(tag, *checks):
        direct_vm.clear_mocks()
        direct_vm.mock_llm(f"(?s).*{tag}_REVIEW.*", json.dumps({
            "checks": [{"verdict": verdict, "line": line} for verdict, line in checks],
        }))
    return mock


def address_hex(value):
    return "0x" + value.hex() if isinstance(value, bytes) else value.as_hex.lower()
