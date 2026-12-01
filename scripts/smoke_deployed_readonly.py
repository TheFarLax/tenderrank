"""Check the three StudioNet deployments against the bundled sources and ABIs."""

import base64
from hashlib import sha256
import json
from pathlib import Path
from time import sleep
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
ENDPOINT = "https://studio.genlayer.com/api"


def rpc(method, *params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    with urlopen(Request(ENDPOINT, body, {"Content-Type": "application/json"}), timeout=25) as response:
        message = json.load(response)
    if "error" in message:
        raise ValueError(f"{method}: {message['error']}")
    sleep(2.15)
    return message["result"]


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def main():
    data = json.loads((ROOT / "deployment_info.json").read_text())
    chain = int(rpc("eth_chainId"), 16)
    check(chain == 61999, "unexpected network")
    for name, entry in data.items():
        address = entry["address"]
        packaged = (ROOT / entry["file"]).read_bytes()
        code = base64.b64decode(rpc("gen_getContractCode", address), validate=True)
        check(code == packaged and sha256(code).hexdigest() == entry["source_sha256"],
              f"{name} source mismatch")
        schema = rpc("gen_getContractSchema", address)
        check(schema == json.loads((ROOT / "verification" / f"{name}_schema.json").read_text()),
              f"{name} ABI mismatch")
        tx = rpc("eth_getTransactionByHash", entry["receipt"])
        destination = (tx.get("data") or {}).get("contract_address") or tx["to_address"]
        check(destination.lower() == address.lower(), f"{name} address mismatch")
        check(tx["type"] == 1, f"{name} receipt is not a deployment")
        check(tx["status"] == "FINALIZED" and tx["result_name"] == "MAJORITY_AGREE",
              f"{name} did not finalize with agreement")
        receipt = tx["consensus_data"]["leader_receipt"]
        leader = receipt[0] if isinstance(receipt, list) else receipt
        check(leader["execution_result"] == "SUCCESS", f"{name} execution did not succeed")
        print(f"PASS {name} {address} ({len(schema['methods'])} methods)")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(str(error)) from error
