# TenderRank on StudioNet

The recorded deployment finalized with majority agreement on StudioNet, chain ID 61999. The source in this package matches the deployed source bytes. [Contract Explorer](https://explorer-studio.genlayer.com/address/0x830e7B69579D57f2729929D721Bb66fBb986fe18) · [Deployment receipt](https://explorer-studio.genlayer.com/tx/0x6125465d6b5e0c7fd8ec643452ba9068b95fb8946786fc6eafaec9192842b7b3)

## Deploy another instance

1. Open [GenLayer Studio](https://studio.genlayer.com/contracts) and select StudioNet.
2. Upload `contracts/tender_rank.py` under **Contracts** and open **Run and Debug**.
3. Use **Normal (Full Consensus)** and deploy with zero constructor arguments. Verify the finalized receipt and successful execution.
4. Read `counts()` for the initial record totals.

Run `make smoke` to check the source, ABI and receipt of the recorded deployment. It makes read-only public RPC calls and uses no wallet.
