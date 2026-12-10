import pytest

from transactions import validate_transaction

from ..test_transactions_validators.transaction_data import (
    override_fees,
    override_service_info,
    override_status_names,
    override_token_info,
    payload_override,
)


@pytest.mark.parametrize(
        "service_info_override, channel_id, status_info_override,token_override," \
        " customer_expected, reopened_expected, entity_time_spent_expected, total_time_expected," \
        " inprogress_by_customer_count_expected, total_calculated_status_count_expected, " \
        "distinct_status_expected, distinct_fee_expected, status_order_expected," \
        "service_info_provided_expected, fee_validation_expected, employee_validation_expected, submit_validation_expected," \
        " entity_intervention_validation_expected, entity_time_validation_expected," \
        "token_existence_expected, token_uniqueness_expected, channel_match_expected, subservice_match_expected",

         [

        (
            override_service_info(service_id="019b2b25-8c5b-43d9-1111-12df79a58cb5", is_automated_cp="false", khadamati_is_automated="false", has_fees_cp="false", khadamati_has_fees="false"),
            "mobile",
            override_status_names(["created_draft", "submitted", "inprogress_by_entity", "closed_approved"],
                                  test_fees=[10, 0, 5, 0]),
            override_token_info([
                {"token_channel_id": "mobile", "token_stage_type": "application", "token_subservice": "019b2b25-8c5b-43d9-1111-12df79a58cb5"},
                {"token_channel_id": "service_center"},
                {"token_channel_id": "online_services"},
                
            ]),
            False, False, 240, 240,                   # customer-return, reopened, entity_time_spent, total_time 
            0, 3,                                     # inprogress_by_customer_count, total_calculated_status_count
            True, True, True,                         # distinct_status, distinct_fee, status_order
            True, False, True, True,                  # service_info_provided, fee_validation, employee_validation, submit_validation
            True, True,                               # entity_intervention_validation, entity_time_validation
            True, True, True, True,                   # token_existence, token_uniqueness, channel_match, subservice_match
        ),
    ],
    ids=[
        "happy_path_mobile",
    ],
)

def test_validate_transaction(service_info_override, channel_id, status_info_override, token_override, 
                          customer_expected, reopened_expected, entity_time_spent_expected, total_time_expected,
                          inprogress_by_customer_count_expected, total_calculated_status_count_expected, 
                          distinct_status_expected, distinct_fee_expected, status_order_expected,
                          service_info_provided_expected, fee_validation_expected, employee_validation_expected, submit_validation_expected, 
                            entity_intervention_validation_expected, entity_time_validation_expected,
                              token_existence_expected, token_uniqueness_expected, channel_match_expected, subservice_match_expected):
    payload = payload_override(service_info=service_info_override, 
                               transaction_channel_id= channel_id, 
                               status_info=status_info_override,                             
                               token_info=token_override,
                               )
    
    result = validate_transaction(payload)
    print([(r["status_name"], r["fees_aed"]) for r in payload["status_info"]])
    assert result["computations"]["has_returned_to_customer"]==customer_expected
    assert result["computations"]["reopened"] ==reopened_expected
    assert result["computations"]["entity_time_spent"] == entity_time_spent_expected
    assert result["computations"]["total_time"] == total_time_expected  
    assert result["computations"]["inprogress_by_customer_count"] == inprogress_by_customer_count_expected
    assert result["computations"]["total_calculated_status_count"] == total_calculated_status_count_expected
    assert result[ "quality"]["distinct_status"] == distinct_status_expected
    assert result[ "quality"]["distinct_fee"] == distinct_fee_expected
    assert result[ "quality"]["status_order"] == status_order_expected
    assert result[ "quality"]["service_info_provided"] == service_info_provided_expected
    assert result[ "quality"]["fee_validation"] == fee_validation_expected
    assert result[ "quality"]["employee_validation"] == employee_validation_expected
    assert result[ "quality"]["submit_validation"] == submit_validation_expected
    assert result[ "quality"]["entity_intervention_validation"] == entity_intervention_validation_expected
    assert result[ "quality"]["entity_time_validation"] == entity_time_validation_expected      
    assert result[ "quality"]["token_existence"] == token_existence_expected
    assert result[ "quality"]["token_uniqueness"]   == token_uniqueness_expected
    assert result[ "quality"]["channel_match"]  == channel_match_expected
    assert result[ "quality"]["subservice_match"]   == subservice_match_expected
    
    

from transactions.main import compute_has_fees, compute_is_automated


# update the test cases to include the new logic for has_fees and is_automated computation

@pytest.mark.parametrize(
    "has_fees_cp, khadamati_has_fees, expected",
    [
        ("true", "true", "true"),
        ("true", "false", "false"),
        
        ("false", "true", "true"),
        ("false", "false", "false"),
         
        ("partial", "true", "partial"),
        ("partial", "false", "false"),
        
    ],
)
def test_compute_has_fees(has_fees_cp, khadamati_has_fees, expected):
    assert compute_has_fees(has_fees_cp, khadamati_has_fees) == expected


@pytest.mark.parametrize(
    "is_automated_cp, khadamati_is_automated, expected",
    [
        ("true", "true", "true"),
        ("true", "false", "false"),

        ("partial", "true", "true"),
        ("partial", "false", "partial"),

        ("false", "false", "false"),
        ("false", "true", "true"),

    ],
)
def test_compute_is_automated(is_automated_cp, khadamati_is_automated, expected):
    assert compute_is_automated(is_automated_cp, khadamati_is_automated) == expected