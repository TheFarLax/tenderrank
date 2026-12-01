"""Compute a TenderRank bid commitment without making a network request."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from secrets import token_hex


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract")
    parser.add_argument("tender_id", type=int)
    parser.add_argument("bidder")
    parser.add_argument("policy_hash")
    parser.add_argument("offer_json", type=Path, help="file containing a single offer object")
    parser.add_argument("--salt", help="existing 64-character lowercase hex salt")
    args = parser.parse_args()
    salt = args.salt if args.salt is not None else token_hex(32)
    for value, label, pattern in (
        (args.contract.lower(), "contract", r"0x[a-f0-9]{40}"),
        (args.bidder.lower(), "bidder", r"0x[a-f0-9]{40}"),
        (args.policy_hash, "policy_hash", r"[a-f0-9]{64}"),
        (salt, "salt", r"[a-f0-9]{64}"),
    ):
        if re.fullmatch(pattern, value) is None:
            parser.error(f"invalid {label}")
    if args.tender_id < 0:
        parser.error("invalid tender id")
    offer = json.loads(args.offer_json.read_text())
    if not isinstance(offer, dict) or offer.keys() != {"price", "delivery_days", "evidence"}:
        parser.error("offer must contain price, delivery_days and evidence")
    for name in ("price", "delivery_days"):
        if type(offer[name]) is not int or offer[name] < 1:
            parser.error(f"{name} must be a positive integer")
    payload = {
        "domain": "TenderRank.bid.v1", "contract": args.contract.lower(),
        "tender_id": args.tender_id, "bidder": args.bidder.lower(),
        "policy_hash": args.policy_hash, "offer": offer, "salt": salt,
    }
    raw = json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    print(json.dumps({"commitment": sha256(raw.encode("ascii")).hexdigest(), "salt": salt}))


if __name__ == "__main__":
    main()
