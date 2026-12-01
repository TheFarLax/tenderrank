# Architecture

TenderRank uses one bounded JSON evidence packet per review. The leader and validators independently classify each rule. The contract verifies the shape, verdict vocabulary and citation bounds and requires exact agreement over the resulting ordered checks. Text and model responses supply the adjudicated findings. Ranking, permissions, credit amounts and state transitions are computed in deterministic Python.

## Lifecycle

A tender progresses through commitment, reveal and review windows. A supplier submits one commitment per tender and can reveal once. The commitment binds the canonical offer, a secret salt, the bidder, contract address, tender ID and policy hash. The buyer may restrict bidding to at most 32 invitees and sets the qualification quorum.

A required criterion must be `MET`. The sum of met criterion weights must reach the quality floor. Price and delivery each score the fractional improvement over their respective ceilings in basis points. The weighted final score combines those two scores with the technical score. Ranking sorts by descending score, ascending price, ascending delivery days and ascending commitment sequence. When the review window expires, only qualified and assessed bids can rank. A tender awards only if its minimum number of qualified bids is met.
