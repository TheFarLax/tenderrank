# TenderRank contract interface

The constructor takes no arguments. IDs begin at zero. JSON-suffixed arguments carry JSON strings. Record views return serialized JSON. Epoch timestamps use UTC seconds.

| Method | Purpose |
| --- | --- |
| `open_tender(reference, policy_json)` | Buyer creates a tender with three fixed windows and a scoring policy. Returns the tender ID. |
| `cancel_tender(tender_id)` | Buyer cancels during the commit phase before any commitment. |
| `commit_bid(tender_id, commitment)` | Supplier commits a SHA-256 digest during the commit phase. |
| `reveal_bid(tender_id, bid_json, salt)` | Supplier reveals the canonical offer and same 32-byte salt during reveal. Returns the offer digest. |
| `assess_bid(tender_id, bidder)` | Anyone reviews a revealed bid in the review window. Returns whether it qualified. |
| `finalize_tender(tender_id)` | Anyone records the ranking and award outcome once the reveal and review conditions are met. |
| `counts()`, `get_tender(tender_id)`, `get_bid(tender_id, bidder)`, `find_tender(buyer, reference)` | Read counts, tender, bid or scoped ID. |

See `verification/tender_rank_schema.json` for exact parameter types.
