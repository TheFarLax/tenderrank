# TenderRank — Sealed-Bid Procurement on GenLayer

A GenLayer Intelligent Contract that seals bids with hash commitments, checks technical evidence through validator consensus, and ranks qualified vendors by price, delivery, and quality.

## StudioNet deployment

- **Address** `0x830e7B69579D57f2729929D721Bb66fBb986fe18`
- **Chain ID** 61999
- **Contract source** `contracts/tender_rank.py`
- **Deployment** [Explorer](https://explorer-studio.genlayer.com/address/0x830e7B69579D57f2729929D721Bb66fBb986fe18) · [Finalized receipt](https://explorer-studio.genlayer.com/tx/0x6125465d6b5e0c7fd8ec643452ba9068b95fb8946786fc6eafaec9192842b7b3)

## Test the package

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make check
make smoke
```

The first Direct Mode run downloads the pinned GenVM SDK. `make check` compiles and tests the contract and verifies the release manifest. `make smoke` rechecks the deployed source, schema and receipt.

[Interface](docs/INTERFACE.md) · [Deployment](docs/DEPLOYMENT.md) · [Worked example](examples/WALKTHROUGH.md) · [Test report](verification/TEST_REPORT.md)
