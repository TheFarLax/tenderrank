# TenderRank worked example

`scenario.json` supplies the example inputs. Serialize the relevant object or array as a string for each `_json` argument. Use separate Studio test wallets for the participant roles in the workflow.

1. The buyer calls `open_tender("library-demo", policy_json)`. Read `get_tender(id)` for the policy hash and deadlines.
2. Compute the commitment offline with `scripts/commit_bid.py` using the address, tender ID, bidder address, policy hash and `examples/tender_offer.json`. Save its generated salt for the reveal. The bidder calls `commit_bid(id, commitment)`.
3. During the reveal window the bidder calls `reveal_bid(id, offer_json, salt)`.
4. After reveal closes, call `assess_bid(id, bidder)` and then `finalize_tender(id)`. The sample has a technical score of 10,000 and a final weighted score of 7,900 basis points when the criterion passes.
