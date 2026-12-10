"""Tests for validate_distinct_fee."""

import pytest

from ..test_transactions_validators.transaction_data import (
    override_fees,
    override_status_names,
    payload_override,
)
from ..validators.distinct_fee import validate_distinct_fee
from ..validators.distinct_status import validate_distinct_status
from ..validators.status_order import validate_status_order


@pytest.mark.parametrize(
    "status_info_override, channel_id, expected",
    [
        (override_fees([0, 10]), "mobile",          True),   # zero ignored, one positive
        (override_fees([10, 20]),  "mobile",          True),   # two distinct positives
        (override_fees([10, 10]),  "mobile",          False),  # duplicate positive
        (override_fees([10, 10]),  "service_center",  None),   # service_center skips
        (override_fees([0, 0]),    "mobile",          None),   # no positives at all
        (override_fees([10, 20]),  "online_services", True),   # distinct on online channel
        (override_fees([30, 10, 30]),  "online_services", False),  # duplicate on online channel
    ],
    ids=[
        "zero_ignored_one_positive_valid",
        "two_distinct_fees_valid",
        "duplicate_fee_invalid",
        "service_center_skip",
        "all_zero_fees_skip",
        "two_distinct_online_valid",
        "duplicate_online_invalid",
    ],
)
def test_distinct_fee(status_info_override, channel_id, expected):
    payload = payload_override(
        status_info=status_info_override,
        transaction_channel_id=channel_id,
    )
    result = validate_distinct_fee(payload["status_info"], channel_id)
    assert result["distinct_fee_result"] == expected



@pytest.mark.parametrize(
    "status_info_override, channel_id, expected",
    [  
        (override_status_names(["created_draft", "inprogress_by_entity", "inprogress_by_entity","closed_approved"],
                               service_id="9b8adef2-0581-43b1-bf7f-a6a943686823" ),
                               "mobile",          True),   # service_exception_and_no_duplication
        (override_status_names(["created_draft", "submitted","closed_approved", "closed_approved"],
                                service_id="9b8adef2-0581-43b1-bf7f-a6a943686823"), 
                                "mobile",          True), # service_exception_with_two_approved_duplication
        (override_status_names(["submitted", "closed_approved", "closed_approved", "closed_approved"],
                                service_id="9b8adef2-0581-43b1-bf7f-a6a943686823"), 
                                "mobile",          False), # service_exception_with_three_approved_duplication 
        (override_status_names(["created_draft","submitted", "inprogress_by_entity", "inprogress_by_entity"],
                               service_id="9b8adef2-0581-43b1-bf7f-a6a943686823") ,
                               "service_center",          None),  # no_duplicate_service_center_skips
        (override_status_names(["created_draft", "closed_approved", "closed_approved", "closed_approved"],
                               service_id="9b8adef2-0581-43b1-bf7f-a6a943686823") ,
                               "service_center",          None),  # duplicate_service_center_skips

        (override_status_names(["inprogress_by_entity", "submitted", "inprogress_by_entity", "closed_approved"],
                               service_id="9b8adef2-0581-43b1-0000-a6a943686823") ,
                               "online_services",  True),   # allow_duplicate_inprogress

        (override_status_names(["created_draft", "inprogress_by_entity", "closed_approved", "closed_approved"],
                                service_id="9b8adef2-0581-43b1-0000-a6a943686823") ,
                                "mobile",          False),   # duplicate_closed

        (override_status_names(["closed_approved","inprogress_by_entity", "reopened_entity", "reopened_entity"],
                               service_id="") , 
                               "online_services", False),   # no_service_duplicate
        (override_status_names(["created_by_external_entity","created_by_external_entity", "created_by_external_entity", "reopened_entity"],
                               service_id="") , 
                               "online_services", False),   # no_service_duplicate_created_by_external_entity
    ],
    ids=[
        "service_exception_and_no_duplication",
        "service_exception_with_two_approved_duplication",
        "service_exception_with_three_approved_duplication",
        "no_duplicate_service_center_skips",
        "duplicate_service_center_skips",
        "allow_duplicate_inprogress",
        "duplicate_closed",
        "no_service_duplicate",
        "no_service_duplicate_created_by_external_entity",
    ],
)
def test_distinct_status(status_info_override, channel_id, expected):
    payload = payload_override(
        status_info=status_info_override,
        transaction_channel_id=channel_id,
    )
    result = validate_distinct_status(payload["status_info"], channel_id)
    assert result["distinct_status_result"] == expected



@pytest.mark.parametrize(
    "status_info_override, channel_id, expected",
    [
        # ── service_center always None ─────────────────────────────────────────
        (override_status_names(["created_draft", "closed_approved", "closed_approved"]),
         "service_center", None),   # correct_service_center_skips
 
        (override_status_names(["created_draft", "submitted", "closed_approved"]),
         "service_center", None),   # incorrect_service_center_skips
 
        (override_status_names(["created_draft", "submitted", "closed_approved"]),
         "mobile", True),           # valid_draft_submitted_approved
 
        (override_status_names(["created_draft", "submitted", "inprogress_by_entity", "closed_approved"]),
         "mobile", True),           # valid_draft_submitted_entity_approved
 
        (override_status_names(["submitted", "inprogress_by_customer", "inprogress_by_entity", "closed_approved"]),
         "online_services", True),  # valid_submitted_customer_entity_approved
 
        (override_status_names(["created_draft", "submitted", "closed_rejected", "reopened_entity"]),
         "mobile", True),           # rejected_reopened_entity_approved
 
        (override_status_names(["created_draft", "submitted", "cancelled_by_customer", "reopened_customer"]),
         "mobile", True),           # valid_cancelled_reopened_customer_approved
 
        (override_status_names(["created_by_entity", "inprogress_by_customer", "closed_approved"]),
         "online_services", True),  # valid_entity_created path
 
        # ── Invalid transitions ────────────────────────────────────────────────
        (override_status_names(["created_draft", "submitted", "inprogress_by_entity", "submitted"]),
         "mobile", False),          # invalid_inprogress_by_entity_submitted
        (override_status_names(["created_draft", "closed_approved", "inprogress_by_entity"]),
         "mobile", False),          # invalid_closed_approved_inprogress_by_entity
 
        (override_status_names(["created_draft", "submitted", "closed_rejected", "submitted"]),
         "mobile", False),          # invalid_closed_rejected_submitted
 
        (override_status_names(["created_draft", "submitted", "cancelled_by_customer", "submitted"]),
         "online_services", False), # invalid_cancelled_submitted

         (override_status_names(["created_draft", "submitted", "cancelled_by_customer", "reopened_entity"]),
         "mobile", False),           # invalid_cancelled_reopened_entity
 
        (override_status_names(["created_by_entity", "submitted"]),
         "mobile", False),          # invalid_created_by_entity_submitted

        (override_status_names(["created_by_external_entity", "submitted", "cancelled_by_customer", "cancelled_by_customer"]),
         "mobile", False),          # invalid_created_by_external_entity_submitted


        (override_status_names(["submitted", "created_by_external_entity","inprogress_by_entity", "cancelled_by_customer"]),
         "mobile", False),          # invalid_submitted_created_by_external_entity

        (override_status_names(["created_by_external_entity", "created_by_external_entity","inprogress_by_entity", "cancelled_by_customer"]),
         "mobile", True),          # valid_created_by_external_entity
    ],
    ids=[
        "skip_correct_service_center",
        "skip_incorrect_service_center",
        "valid_draft_submitted_approved",
        "valid_draft_submitted_entity_approved",
        "valid_submitted_customer_entity_approved",
        "rejected_reopened_entity_approved",
        "valid_cancelled_reopened_customer_approved",
        "valid_entity_created_path",
        "invalid_inprogress_by_entity_submitted",
        "invalid_approved_inprogress_by_entity",
        "invalid_rejected_submitted",
        "invalid_cancelled_submitted",
        "invalid_cancelled_reopened_entity",
        "invalid_created_by_entity_submitted",
        "invalid_created_by_external_entity_submitted",
        "invalid_submitted_created_by_external_entity",
        "valid_created_by_external_entity",
    ],
)

def test_status_order(status_info_override, channel_id, expected):
    payload = payload_override(
        status_info=status_info_override,
        transaction_channel_id=channel_id,
    )
    result = validate_status_order(payload["status_info"], channel_id)
    assert result["status_order_results"] == expected
