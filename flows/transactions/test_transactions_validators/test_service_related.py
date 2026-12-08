import pytest

from ..test_transactions_validators.transaction_data import (
    override_service_info,
    override_status_flags,
    payload_override,
)
from ..validators.service_validator import validate_service_related

""" 
the function validate_service_related takes:
    payload: Dict[str, Any], status_flags: Dict[str, bool], entity_time_spent: float) 
    
"""
# -----------------------------------------------------------------------------------------------------------
#                                     service_info_provided                                                 -
# -----------------------------------------------------------------------------------------------------------

def test_service_info_provided():
    # skip_service_center_no_service_info
    payload = payload_override(transaction_channel_id="service_center", service_info=None)
    result = validate_service_related(payload, {}, 0)
    assert result["service_info_provided"] is None

    # mobile_online_no_service_info
    payload = payload_override(transaction_channel_id="mobile", service_info=None)
    result = validate_service_related(payload, {}, 0)
    assert result["service_info_provided"] is False

    # mobile_online_with_service_info
    payload = payload_override(transaction_channel_id="mobile", service_info={"some": "info"})
    result = validate_service_related(payload, {}, 0)
    assert result["service_info_provided"] is True

# -----------------------------------------------------------------------------------------------------------
#                                     fee_validation                                                -
# -----------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize(
    "service_info_override, channel_id, flags_override, expected",
    [
     (override_service_info(has_fees_cp="false", khadamati_has_fees = "false", service_id="52e30c18-61e8-4ddf-8c49-2effebba96d6"), 
      "mobile", override_status_flags(has_draft_cancelled_only=True, has_fee=False), None), # service_exception
    
     (None,                                         "mobile",         override_status_flags(has_fee=True),  None),  # no_service_info_fees 
     
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"),    "service_center", 
      override_status_flags(has_fee=True),  None),  # channel_service_fees
     
     (override_service_info(has_fees_cp="true",  khadamati_has_fees = "true"),    "service_center", 
      override_status_flags(has_fee=False), None),  # channel_service_center_no_fees 
     
     (override_service_info(has_fees_cp="partial",  khadamati_has_fees = "true"), "mobile",         
      override_status_flags(has_fee=True),  None),  # partial_fees
     (override_service_info(has_fees_cp="partial", khadamati_has_fees = "true"), "mobile",         override_status_flags(has_fee=False), None),  # partial_no_fees

     (override_service_info(has_fees_cp="false", khadamati_has_fees = "false"),   "mobile", override_status_flags(has_fee=True),  False),  # not_required_fee_with_fees
     (override_service_info(has_fees_cp="false", khadamati_has_fees = "false"),   "mobile", override_status_flags(has_fee=False), True),   # not_required_fee_no_fees
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"),    "mobile", override_status_flags(has_fee=True),  True),   # required_fee_with_fees
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"),    "mobile", override_status_flags(has_fee=False), False),  # required_fee_no_fees
    
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"), "mobile", 
      override_status_flags(has_submitted_cancelled_only=True, has_cancelled_by_customer_with_status_other_than_draft= True, has_fee=True),   None), # required_fee_with_fees_submitted_cancelled
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"), "mobile", 
      override_status_flags(has_submitted_cancelled_only=True,has_cancelled_by_customer_with_status_other_than_draft= True, has_fee=False),  None), # required_fee_no_fees_submitted_cancelled
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"), "mobile", override_status_flags(has_draft_rejected_only=True, has_fee=True),        False),# required_fee_with_fees_draft_rejected
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"), "mobile", override_status_flags(has_draft_rejected_only=True, has_fee=False),       True), # required_fee_no_fees_draft_rejected
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"), "mobile",
      override_status_flags(has_draft_cancelled_only=True, has_cancelled_by_customer_with_status_other_than_draft= True, has_fee=True),       None), # required_fee_with_fees_draft_cancelled
     (override_service_info(has_fees_cp="True", khadamati_has_fees = "true"), "mobile",
      override_status_flags(has_draft_cancelled_only=True,has_cancelled_by_customer_with_status_other_than_draft= True, has_fee=False),      None), # required_fee_no_fees_draft_cancelled
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"), "mobile",
      override_status_flags(has_external_cancelled_only=True, has_cancelled_by_customer_with_status_other_than_draft= True, has_fee=True),   None), # required_fee_with_fees_external_cancelled
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"), "mobile", override_status_flags(has_external_cancelled_only=True, has_fee=False),   True), # required_fee_no_fees_external_cancelled
     (override_service_info(has_fees_cp="true", khadamati_has_fees = "true"), "mobile", override_status_flags(has_cancelled_by_customer_with_status_other_than_draft = True, has_fee=False), None), # required_fee_no_fees_cancelled_by_customer
     (override_service_info(has_fees_cp="true"), "mobile", override_status_flags(has_cancelled_by_customer_with_status_other_than_draft = True, has_fee=True), None), # required_fee_fees_provided_cancelled_by_customer
     
     ],
    ids= [
        "service_exception",
        "no_service_info_fees",
        "channel_service_fees",
        "channel_service_center_no_fees",
        "partial_fees",
        "partial_no_fees",
        "not_required_fee_with_fees",
        "not_required_fee_no_fees",
        "required_fee_with_fees",
        "required_fee_no_fees",
        "required_fee_with_fees_submitted_cancelled",
        "required_fee_no_fees_submitted_cancelled",
        "required_fee_with_fees_draft_rejected",
        "required_fee_no_fees_draft_rejected",
        "required_fee_with_fees_draft_cancelled",
        "required_fee_no_fees_draft_cancelled",
        "required_fee_with_fees_external_cancelled",
        "required_fee_no_fees_external_cancelled",
        "required_fee_no_fees_cancelled_by_customer",
        "required_fee_fees_provided_cancelled_by_customer",
    ],
)
def test_fee_validation(service_info_override, channel_id, flags_override, expected):
    payload = payload_override(service_info=service_info_override, transaction_channel_id= channel_id)
    result = validate_service_related(payload, flags_override, entity_time_spent=50)
    assert result["fee_validation"] == expected

#-----------------------------------------------------------------------------------------------------------
#                                         Submit validation                                                 -
# -----------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize(
    "service_info_override, channel_id, flags_override, expected",
      [
     (override_service_info(is_automated_cp="false", khadamati_is_automated ="false", service_id="40a65136-0335-4efd-ab88-1e36ce774f63"), 
      "mobile", override_status_flags(has_submitted=False,has_inprogress_by_customer=False, has_draft_cancelled_only=True), True), # nosubmit_service_exception_cancled
    
    (override_service_info(is_automated_cp="false", khadamati_is_automated ="false", service_id="40a65136-0335-4efd-ab88-1e36ce774f63"), 
      "mobile", override_status_flags(has_submitted=False, has_draft_rejected_only=True), True), # nosubmit_service_exception_rejected

     (override_service_info(is_automated_cp="false",  khadamati_is_automated ="false", service_id="40a65136-0335-4efd-ab88-1e36ce774f63"),  
      "mobile", override_status_flags(has_inprogress_by_customer=False), False), # no_submit_no_customer_progress_service_exception

    (override_service_info(is_automated_cp="false", khadamati_is_automated ="false", service_id="40a65136-0335-4efd-ab88-1e36ce774f63"), 
      "mobile", override_status_flags(has_submitted=True,has_inprogress_by_customer=True), False), # submit_service_exception_start_with_inprogress

    (override_service_info(is_automated_cp="false", khadamati_is_automated ="false", service_id="40a65136-0335-4efd-ab88-1e36ce774f63"), 
      "mobile", override_status_flags(has_submitted=False,has_inprogress_by_customer=True), True), # nosubmit_service_exception_start_with_inprogress

  
    (override_service_info(is_automated_cp="false", khadamati_is_automated ="false", service_id="40a65136-0335-4efd-ab88-1e36ce774f63"), 
      "mobile", override_status_flags(has_created_by_external_entity=True), False), # inprogress_service_exception_external_entity
    
    (override_service_info(is_automated_cp="false", khadamati_is_automated ="false", service_id="40a65136-0335-4efd-ab88-1e36ce774f60"), 
      "mobile", override_status_flags(has_submitted=False, has_inprogress_by_customer=False,has_created_by_external_entity=True), True), # inprogress_service_exception_created_external

     (None,                                         "mobile",         override_status_flags(has_submitted=False),  None),  # no_service_info_submit
     (None,                                         "mobile",         override_status_flags(has_submitted=True),  None),   # no_service_info_no-submit
     (override_service_info(is_automated_cp="true",  khadamati_is_automated ="true"),   "service_center", override_status_flags(has_submitted=True),  None),  # center_submit
     (override_service_info(is_automated_cp="false", khadamati_is_automated ="false"),   "service_center", override_status_flags(has_submitted=False), None),  # center_no_submit
     (override_service_info(is_automated_cp="partial", khadamati_is_automated ="false"), "mobile",         override_status_flags(has_submitted=True),  None),  # partial_submit
     (override_service_info(is_automated_cp="partial", khadamati_is_automated ="false"), "mobile",         override_status_flags(has_submitted=False), None),  # partial_no_submit

     (override_service_info(is_automated_cp="true",  khadamati_is_automated ="true"),    "mobile", override_status_flags(has_submitted=True),  None),   # automated_with_submit
     (override_service_info(is_automated_cp="true",  khadamati_is_automated ="true"),    "mobile", override_status_flags(has_submitted=False), None),   # automated_no_submit
    
      (override_service_info(is_automated_cp="false", khadamati_is_automated ="false",  service_id="40a65136-0335-0000-0000-1e36ce774f63"), 
      "mobile", override_status_flags(has_submitted=False, has_draft_rejected_only=True), True), # nosubmit_not_automated_rejected

     (override_service_info(is_automated_cp="false",  khadamati_is_automated ="false",  service_id="40a65136-0335-0000-0000-1e36ce774f63"), 
      "mobile", override_status_flags(has_submitted=False, has_draft_cancelled_only=True), True), # nosubmit_not_automated_cancelled

    (override_service_info(is_automated_cp="false", khadamati_is_automated="false", service_id="40a65136-0335-0000-0000-1e36ce774f63"), 
      "mobile", override_status_flags(has_submitted=False), False), # nosubmit_not_automated
          
    (override_service_info(is_automated_cp="false", khadamati_is_automated="false", service_id="40a65136-0335-0000-0000-1e36ce774f63"), 
      "mobile", override_status_flags(has_submitted=True), True), # submit_not_automated

     (override_service_info(is_automated_cp="false",  khadamati_is_automated ="false"), 
      "mobile", override_status_flags(has_created_by_external_entity=True, has_submitted=True), False), # submited_with_external_entity

    (override_service_info(is_automated_cp="false",  khadamati_is_automated ="false"), 
      "mobile", override_status_flags(has_created_by_external_entity=True, has_submitted=False), True), # no_submited_with_external_entity


         ],
    ids= [
        "nosubmit_service_exception_cancled",
        "nosubmit_service_exception_rejected",
        "no_submit_no_customer_progress_service_exception",
        "submit_service_exception_start_with_inprogress",
        "nosubmit_service_exception_start_with_inprogress",
        "inprogress_service_exception_external_entity",
        "inprogress_service_exception_created_external",
        "no_service_info_submit",
        "no_service_info_no-submit",
        "center_submit",
        "center_no_submit",
        "partial_submit",
        "partial_no_submit",
        "automated_with_submit",
        "automated_no_submit",    
        "nosubmit_not_automated_rejected",
        "nosubmit_not_automated_cancelled",
        "nosubmit_not_automated",
        "submit_not_automated",
        "submited_with_external_entity",
        "no_submited_with_external_entity",
    ],
)
def test_submit_validation(service_info_override, channel_id, flags_override, expected):
    payload = payload_override(service_info=service_info_override, transaction_channel_id= channel_id)
    result = validate_service_related(payload, flags_override, entity_time_spent=60)
    assert result["submit_validation"] == expected

# -----------------------------------------------------------------------------------------------------------
#                                    Entity intervention validation                                         -
# -----------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize(
    "service_info_override, channel_id, flags_override, expected",
    [
     (None,                                             "mobile", 
      override_status_flags(has_inprogress_by_entity=True), None),  
      # no_service_info_with_entity_inprogress   
     (None,                                             "mobile", 
      override_status_flags(has_inprogress_by_entity=False), None), 
        # no_service_info_no_entity_inprogress   
     (override_service_info(is_automated_cp="true", khadamati_is_automated="true"),    "service_center",
       override_status_flags(has_inprogress_by_entity=True), None),  
       # service_center_with_entity_inprogress  
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"),   "service_center", 
      override_status_flags(has_inprogress_by_entity=False),  None),  
      # service_center_no_entity_inprogress   
     (override_service_info(is_automated_cp="partial", khadamati_is_automated="false"), "mobile", 
      override_status_flags(has_inprogress_by_entity=True), None),  
      # partial_with_entity_inprogress
     (override_service_info(is_automated_cp="partial", khadamati_is_automated="false"), "mobile", 
      override_status_flags(has_inprogress_by_entity=False),  None),  
      # partial_no_entity_inprogress

     (override_service_info(is_automated_cp="true", khadamati_is_automated="true"),    "mobile", 
      override_status_flags(has_inprogress_by_entity=False), True), 
      # automated_no_entity_inprogress

     (override_service_info(is_automated_cp="true", khadamati_is_automated="true"),    "mobile", 
      override_status_flags(has_inprogress_by_entity=True), False), 
      # automated_with_entity_inprogress

     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"),    "mobile", 
      override_status_flags(has_inprogress_by_entity=True),  True),  
      # not_automated_with_entity_inprogress

     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"),    "mobile", 
      override_status_flags(has_inprogress_by_entity=False), False),  
      # not_automated_no_entity_inprogress

     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", 
      override_status_flags(has_inprogress_by_entity=False, has_cancelled_by_customer=True, has_submitted_cancelled_only=True),  None),
        # not_automated_no_entity_submitted_cancelled_only
     
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", 
      override_status_flags(has_inprogress_by_entity=False, has_draft_rejected_only=True), True), 
      # not_automated_no_entity_draft_rejected_only
          
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", 
      override_status_flags(has_inprogress_by_entity=False, has_draft_cancelled_only=True, has_cancelled_by_customer=True),   None), 
        # not_automated_draft_cancelled_only

     (override_service_info(is_automated_cp="false" , khadamati_is_automated="false"  ), 
      "mobile", override_status_flags(has_inprogress_by_entity=False, has_external_cancelled_only=True,has_cancelled_by_customer=True), None),
        # not_automated_external_cancelled_only

     (override_service_info(is_automated_cp="false",  khadamati_is_automated="false", service_id="8636f6d3-ceda-45b1-bd94-a87936ee09ca"), 
      "mobile", override_status_flags(has_inprogress_by_entity=True), None),
        # service_in_entity_intervention_exception_list_with_entity_inprogress    
     
     (override_service_info(is_automated_cp="false",  khadamati_is_automated="false", service_id="8636f6d3-ceda-45b1-bd94-a87936ee09ca"), 
      "mobile", override_status_flags(has_inprogress_by_entity=False), None),
        # service_in_entity_intervention_exception_list_no_entity_inprogress     

     (override_service_info(is_automated_cp="false", khadamati_is_automated="false", service_id="018e2be2-63d9-4c67-9996-19ce60cc5412"), 
      "mobile", override_status_flags(has_inprogress_by_entity=True), None),
        # service_in_entity_intervention_exception_list_with_entity_inprogress_test 
        
        
      (override_service_info(is_automated_cp="partial", khadamati_is_automated="true"), "mobile", 
      override_status_flags(has_inprogress_by_entity=True), False),  
      # khadamati_is_true_with_entity_inprogress
      
      (override_service_info(is_automated_cp="false", khadamati_is_automated="true"), "mobile", 
      override_status_flags(has_inprogress_by_entity=True), False),  
      # khadamati_true_cp_false_with_entity_inprogress

     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", 
      override_status_flags(has_inprogress_by_entity=True, has_cancelled_by_customer=True), None),  
      # not_automated_has_cancelled
     ],
    ids= [
        "no_service_info_with_entity_inprogress",
        "no_service_info_no_entity_inprogress",
        "service_center_with_entity_inprogress",
        "service_center_no_entity_inprogress",
        "partial_with_entity_inprogress",
        "partial_no_entity_inprogress",
        "automated_no_entity_inprogress",
        "automated_with_entity_inprogress",
        "not_automated_with_entity_inprogress",
        "not_automated_no_entity_inprogress",
        "not_automated_no_entity_submitted_cancelled_only",
        "not_automated_no_entity_draft_rejected_only",
        "not_automated_no_entity_draft_cancelled_only",
        "not_automated_external_cancelled_only",
        "service_in_entity_intervention_exception_list",
        "service_in_entity_intervention_exception_list_no_entity_inprogress",
        "service_in_entity_intervention_exception_list_with_entity_inprogress_test",
        "khadamati_is_true_with_entity_inprogress",
        "khadamati_true_cp_false_with_entity_inprogress",
        "not_automated_has_cancelled"
    ],
)
def test_entity_validation(service_info_override, channel_id, flags_override, expected):
    payload = payload_override(service_info=service_info_override, transaction_channel_id= channel_id)
    result = validate_service_related(payload, flags_override, entity_time_spent= 60)
    assert result["entity_validation"] == expected

# -----------------------------------------------------------------------------------------------------------
#                                     actual_time_validation                                                -
# -----------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize(
    "service_info_override, channel_id, flags_override, entity_time_spent, expected",
    [
     (None,                                             "mobile", override_status_flags(),                   120, None),  # no_service_info   
     (override_service_info(is_automated_cp="true", khadamati_is_automated="true"),    "service_center", override_status_flags(),           120, None),  # channel_service_center>60   
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"),   "service_center", override_status_flags(),           60,  None),  # channel_service_center=60   
     (override_service_info(is_automated_cp="partial", khadamati_is_automated="false"), "mobile", override_status_flags(has_submitted=True), 120, None),  # partial_time>60
     (override_service_info(is_automated_cp="partial", khadamati_is_automated="false"), "mobile", override_status_flags(has_submitted=True), 60,  None),  # partial_time=60
     (override_service_info(is_automated_cp="true", khadamati_is_automated="true"),    "mobile", override_status_flags(has_submitted=True), 120, False), # automated_time>60
     (override_service_info(is_automated_cp="true", khadamati_is_automated="true"),    "mobile", override_status_flags(has_submitted=True), 60,  True),  # automated_time=60

     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"),   "mobile", override_status_flags(has_submitted=True), 120, True),  # not_automated_time>60
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"),   "mobile", override_status_flags(has_submitted=True), 60,  False), # not_automated_time=60

    
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", 
      override_status_flags(has_cancelled_by_customer=True), 60,  None), # not_automated_submitted_cancelled_only_60
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", 
      override_status_flags(has_draft_rejected_only=True),      50,  True), # not_automated_draft_rejected_only_60
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile",
      override_status_flags(has_draft_rejected_only=True),      120, True), # not_automated_draft_rejected_only_120
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile",
      override_status_flags(has_draft_cancelled_only=True, has_cancelled_by_customer=True),     10,  None), # not_automated_draft_cancelled_only_10
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile",
      override_status_flags(has_external_cancelled_only=True, has_cancelled_by_customer=True),  10, None), # not_automated_external_cancelled_only_10
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false", service_id="87a08ba9-84f2-4e6d-b269-85f8c549b185"),
       "mobile", override_status_flags(has_submitted=True),  10, None), # service_in_completion_time_exception_list
     
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), 
      "mobile", override_status_flags(has_submitted=True, emp_names={"call center department"}), 120, None),  #emp_name_is_exception_list
          
    
     ],
    ids= [
        "no_service_info",
        "channel_service_center>60",
        "channel_service_center=60",
        "partial_time>60",
        "partial_time=60",
        "automated_time>60",
        "automated_time=60",
        "not_automated_time>60",
        "not_automated_time=60",
        "not_automated_submitted_cancelled_60",
        "not_automated_draft_rejected_60",   
        "not_automated_draft_rejected_>60",
        "not_automated_draft_cancelled_60",
        "not_automated_external_cancelled_60",
        "service_in_completion_time_exception_list",
        "emp_name_is_exception_list"

    ],
)
def test_entity_time_spent_validation(service_info_override, channel_id, flags_override, entity_time_spent, expected):
    payload = payload_override(service_info=service_info_override, transaction_channel_id= channel_id)
    result = validate_service_related(payload, flags_override, entity_time_spent)
    assert result["actual_time_validation"] == expected


# -----------------------------------------------------------------------------------------------------------
#                                     Employee validation                                              -
# -----------------------------------------------------------------------------------------------------------

# any exception for has_draft_cancelled_only?

@pytest.mark.parametrize(
    "service_info_override, channel_id, flags_override, expected",
    [
     (None,                                             "mobile", override_status_flags( has_emp = True), None),  # emp_no_service_info   

      (override_service_info(is_automated_cp="true", khadamati_is_automated="false", service_id="dc8ea86d-097c-462b-8b9e-cdb6ff570d21"),    
       "mobile", override_status_flags(has_emp = True), None), # emp_Service_Exception"

     (override_service_info(is_automated_cp="true", khadamati_is_automated="true"),    "service_center", override_status_flags(has_emp = True), None),  # center_with_emp  
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"),   "service_center", override_status_flags(has_emp = False),  None),  # center_without_emp
     (override_service_info(is_automated_cp="partial", khadamati_is_automated="false"), "mobile", override_status_flags(has_emp = True), None),  # partial_emp
     (override_service_info(is_automated_cp="partial", khadamati_is_automated="false"), "mobile", override_status_flags(has_emp = False), None),  # partial_no_emp

     (override_service_info(is_automated_cp="true", khadamati_is_automated="true"),    "mobile", override_status_flags(has_emp = True), False), # automated_emp
     (override_service_info(is_automated_cp="true", khadamati_is_automated="true"),    "mobile", override_status_flags(has_emp = False),  True),  # automated_no_emp

     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"),   "mobile", override_status_flags(has_emp = True),  True),  # not_automated_emp
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"),   "mobile", override_status_flags(has_emp = False),  False),  # not_automated_no_emp
    
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", override_status_flags(has_emp = True,has_submitted_cancelled_only=True),  True), # not_automated_emp_submit_cancelled
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", override_status_flags(has_emp = True, has_draft_rejected_only=True),   False), # not_automated_emp_draft_rejected
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", override_status_flags(has_emp = True, has_draft_cancelled_only=True),   False), # not_automated_emp_draft_cancelled

     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", override_status_flags(has_emp = False,has_cancelled_by_customer_with_status_other_than_draft=True),  None), # not_automated_no_emp_submit_cancelled
     
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", override_status_flags(has_emp = False, has_draft_rejected_only=True),   True), # not_automated_no_emp_draft_rejected
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), "mobile", override_status_flags(has_emp = False, has_draft_cancelled_only=True),   True), # not_automated_no_emp_draft_cancelled
     (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), 
      "mobile", override_status_flags(has_emp = False, has_external_cancelled_only=True,
                                      has_cancelled_by_customer_with_status_other_than_draft=True), None), #not_automated_no_emp_external_cancelled
    (override_service_info(is_automated_cp="false", khadamati_is_automated="false"), 
     "mobile", override_status_flags(has_emp = True, has_cancelled_by_customer_with_status_other_than_draft=True ), None), #not_automated_has_emp_customer_cancelled


       
     ],
    ids= [
        "emp_no_service_info",
        "emp_Service_Exception",
        "center_with_emp",
        "center_without_emp",
        "partial_emp",
        "partial_no_emp",
        "automated_emp",
        "automated_no_emp",
        "not_automated_emp",
        "not_automated_no_emp",
        "not_automated_emp_submit_cancelled",
        "not_automated_emp_draft_rejected",
        "not_automated_emp_draft_cancelled",
        "not_automated_no_emp_submit_cancelled",
        "not_automated_no_emp_draft_rejected",
        "not_automated_no_emp_draft_cancelled",
        "not_automated_no_emp_external_cancelled",
        "not_automated_has_emp_customer_cancelled",
    ],
)
def test_employee_validation(service_info_override, channel_id, flags_override, expected):
    payload = payload_override(service_info=service_info_override, transaction_channel_id= channel_id)
    result = validate_service_related(payload, flags_override, entity_time_spent= 60)
    assert result["employee_validation"] == expected

