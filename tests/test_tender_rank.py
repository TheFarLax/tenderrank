from hashlib import sha256
import json

import pytest

from conftest import START, address_hex


OFFER = {"price": 45, "delivery_days": 7, "evidence": ["The printer supports duplex output."]}
SECRET = "a" * 64


def policy(**overrides):
    return json.dumps({
        "title": "Library printer", "commit_seconds": 60, "reveal_seconds": 60,
        "review_seconds": 60, "price_ceiling": 100, "max_delivery_days": 20,
        "min_qualified": 1, "quality_floor_bps": 5000, "price_weight_bps": 3500,
        "delivery_weight_bps": 1500, "invitees": [],
        "criteria": [{"id": "duplex", "rule": "Must support duplex.", "weight_bps": 10000, "required": True}],
        **overrides,
    })


@pytest.fixture
def tender(deploy):
    contract = deploy("tender_rank")
    assert contract.open_tender("printer", policy()) == 0
    return contract


def commitment(contract, vm, bidder, tender_id=0, offer=OFFER, salt=SECRET):
    tender = json.loads(contract.get_tender(tender_id))
    payload = {
        "domain": "TenderRank.bid.v1", "contract": address_hex(vm._contract_address),
        "tender_id": tender_id, "bidder": address_hex(bidder),
        "policy_hash": tender["policy_hash"], "offer": offer, "salt": salt,
    }
    raw = json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    return sha256(raw.encode("ascii")).hexdigest()


def commit(contract, vm, bidder, tender_id=0, offer=OFFER, salt=SECRET):
    digest = commitment(contract, vm, bidder, tender_id, offer, salt)
    with vm.prank(bidder):
        contract.commit_bid(tender_id, digest)


def reveal(contract, vm, bidder, tender_id=0, offer=OFFER, salt=SECRET):
    with vm.prank(bidder):
        return contract.reveal_bid(tender_id, json.dumps(offer), salt)


def test_binding_and_phase_boundaries(tender, direct_vm, direct_bob, warp):
    commit(tender, direct_vm, direct_bob)
    with pytest.raises(Exception, match="reveal phase"):
        reveal(tender, direct_vm, direct_bob)
    with pytest.raises(Exception, match="empty commitment"):
        tender.cancel_tender(0)
    warp(START + 60)
    with pytest.raises(Exception, match="commitment mismatch"):
        reveal(tender, direct_vm, direct_bob, salt="b" * 64)
    with pytest.raises(Exception, match="commitment mismatch"):
        reveal(tender, direct_vm, direct_bob, offer={**OFFER, "price": 46})
    assert len(reveal(tender, direct_vm, direct_bob)) == 64
    with pytest.raises(Exception, match="already revealed"):
        reveal(tender, direct_vm, direct_bob)
    assert json.loads(tender.get_tender(0))["revealed"] == 1


def test_ranking_breaks_exact_score_tie_by_commit_sequence(
    tender, direct_vm, direct_bob, direct_charlie, warp, model
):
    commit(tender, direct_vm, direct_bob)
    commit(tender, direct_vm, direct_charlie, salt="c" * 64)
    warp(START + 60)
    reveal(tender, direct_vm, direct_charlie, salt="c" * 64)
    reveal(tender, direct_vm, direct_bob)
    warp(START + 120)
    model("TENDERRANK", ("MET", 0))
    assert tender.assess_bid(0, address_hex(direct_charlie))
    assert direct_vm.run_validator()
    with pytest.raises(Exception, match="not ready"):
        tender.finalize_tender(0)
    assert tender.assess_bid(0, address_hex(direct_bob))
    assert tender.finalize_tender(0) == "AWARDED"
    ranked = json.loads(tender.get_tender(0))["ranking"]
    assert [row["bidder"] for row in ranked] == [address_hex(direct_bob), address_hex(direct_charlie)]
    assert ranked[0]["score_bps"] == ranked[1]["score_bps"] == 7900


def test_invite_filter_required_criteria_and_quorum(deploy, direct_vm, direct_bob, direct_charlie, warp, model):
    contract = deploy("tender_rank")
    contract.open_tender("invite", policy(invitees=[address_hex(direct_bob)]))
    with direct_vm.prank(direct_charlie), pytest.raises(Exception, match="not invited"):
        contract.commit_bid(0, SECRET)
    commit(contract, direct_vm, direct_bob)
    warp(START + 60)
    reveal(contract, direct_vm, direct_bob)
    warp(START + 120)
    model("TENDERRANK", ("UNKNOWN", -1))
    assert not contract.assess_bid(0, address_hex(direct_bob))
    assert contract.finalize_tender(0) == "NO_AWARD"


def test_no_reveal_or_review_cannot_be_ranked(tender, direct_vm, direct_bob, warp):
    commit(tender, direct_vm, direct_bob)
    warp(START + 120)
    assert tender.finalize_tender(0) == "NO_AWARD"
    assert json.loads(tender.get_bid(0, address_hex(direct_bob)))["offer"] is None


def test_unreviewed_revealed_bid_excluded_at_review_deadline(tender, direct_vm, direct_bob, warp):
    commit(tender, direct_vm, direct_bob)
    warp(START + 60)
    reveal(tender, direct_vm, direct_bob)
    warp(START + 180)
    assert tender.finalize_tender(0) == "NO_AWARD"


def test_consensus_rejects_changed_citation(tender, direct_vm, direct_bob, warp, model):
    offer = {**OFFER, "evidence": OFFER["evidence"] + ["Duplex mode is included."]}
    commit(tender, direct_vm, direct_bob, offer=offer)
    warp(START + 60)
    reveal(tender, direct_vm, direct_bob, offer=offer)
    warp(START + 120)
    model("TENDERRANK", ("MET", 0))
    assert tender.assess_bid(0, address_hex(direct_bob))
    assert direct_vm.run_validator()
    assert not direct_vm.run_validator(leader_result='[{"line":1,"verdict":"MET"}]')


def test_same_commitment_does_not_replay_on_another_tender(tender, direct_vm, direct_bob, warp):
    other = tender.open_tender("other-printer", policy())
    digest = commitment(tender, direct_vm, direct_bob)
    with direct_vm.prank(direct_bob):
        tender.commit_bid(other, digest)
    warp(START + 60)
    with pytest.raises(Exception, match="commitment mismatch"):
        reveal(tender, direct_vm, direct_bob, tender_id=other)
