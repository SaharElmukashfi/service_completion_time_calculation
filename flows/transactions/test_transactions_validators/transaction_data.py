
from ..main import compute_has_fees, compute_is_automated

def payload_override(**overrides):
    payload = transaction_payload.copy()
    payload.update(overrides)
    return payload


def override_token_info(test_tokens: list[dict]) -> list[dict]:
    """
    Replace token_info entries by index.
    extra rows keep their original values.
    """
    rows = [token.copy() for token in transaction_payload["token_info"]]
    for i, overrides in enumerate(test_tokens):
        rows[i].update(overrides)
    return rows

def override_fees(test_fees: list[float]) -> list[dict]:
    """
    fees[i] is applied to status_info[i]; extra rows keep their original fee.
    """
    rows = [row.copy() for row in transaction_payload["status_info"]]
    for i, fee in enumerate(test_fees):
        rows[i]["fees_aed"] = fee
    return rows

# def override_status_names(test_status_names, service_id=None):
#     """
#     Replace status_name on each row and optionally inject service_id into every row.
#     validate_distinct_status reads service_id from status_info[0] in input_process_script.
#     """
#     rows = [row.copy() for row in transaction_payload["status_info"]]
#     for i, status_name in enumerate(test_status_names):
#         rows[i]["status_name"] = status_name
#         if service_id is not None:
#             rows[i]["service_id"] = service_id
#     return rows
def override_status_names(test_status_names, service_id=None, test_fees=None):
    """
    Replace status_name on each row, optionally inject service_id into every row,
    and optionally override fees_aed per row.
    """
    rows = [row.copy() for row in transaction_payload["status_info"]]
    for i, status_name in enumerate(test_status_names):
        rows[i]["status_name"] = status_name
        if service_id is not None:
            rows[i]["service_id"] = service_id
    if test_fees is not None:
        for i, fee in enumerate(test_fees):
            rows[i]["fees_aed"] = fee
    return rows 

def override_service_info(**overrides):
    service = transaction_payload["service_info"].copy()
    service.update(overrides)
    service["updated_has_fees"] = compute_has_fees(
        service.get("has_fees_cp"),
        service.get("khadamati_has_fees"),
    )

    service["updated_is_automated"] = compute_is_automated(
        service.get("is_automated_cp"),
        service.get("khadamati_is_automated"),
    )
    return service


def override_status_flags(**overrides):
    """
    Pass only the flags relevant to the test case. everything else will be False.
    """
    defaults = {
        'emp_names': {'user', 'system',},
        "has_created_by_entity": False,
        "has_created_draft": False,
        "has_submitted": False,
        "has_inprogress_by_customer": False,
        "has_inprogress_by_entity": False,
        "has_closed_rejected": False,
        "has_closed_approved": False,
        "has_cancelled_by_customer": False,
        "has_reopened_customer": False,
        "has_reopened_entity": False,
        "has_created_by_external_entity": False,
        "has_created": False,
        "has_emp": False,
        "has_fee": False,
        "has_submitted_cancelled_only": False,
        "has_draft_rejected_only": False,
        "has_draft_cancelled_only": False,
        "has_external_cancelled_only": False ,
       
    }
    return {**defaults, **overrides}


transaction_payload = {
  "transaction_data": "019b2b11-f852-4a73-b097-56306ac2015f",
  "transaction_channel_id" : "mobile",
  "entity_id": "c814cf11-56ea-4d22-a5e0-f286dd49de9b",
  "token_info": [
{
  "token": "019b2b25-8c5b-43d9-8383-12df79a58cb5",
  "token_channel_id": "mobile",
  "token_created_at": "2025-12-17T07:10:39.716806+00:00",
  "token_subservice": "40a65136-0335-0000-0000-1e36ce774f63"
} ,
{
  "token": "019b2b25-8c5b-43d9-0000-12df79a58cb5",
  "token_channel_id": "service_center",
  "token_created_at": "2025-12-17T07:10:39.716806+00:00",
  "token_subservice": "40a65136-0335-0000-0000-1e36ce774f63"
},
{
  "token": "019b2b25-8c5b-43d9-1111-12df79a58cb5",
  "token_channel_id": "service_center",
  "token_created_at": "2025-12-17T07:10:39.716806+00:00",
  "token_subservice": "40a65136-0335-0000-0000-1e36ce774f63"
}

     ],
  "service_info": {
    "service_id":"40a65136-0335-0000-0000-1e36ce774f63",
    "has_fees_cp":"true",
    "is_automated_cp":"true",
    "khadamati_has_fees":"true",
    "khadamati_is_automated":"true",
    "completion_time": 1209600,
    "service_target_config": {
      "default": {
        "end_status": [ "closed_approved", "closed_rejected", "cancelled_by_customer" ],
        "start_status": [ "submitted" , "inprogress_by_entity" ],
        "completion_time": 0,
        "included_public_holidays": [],
        "include_weekends": "true"
        }  
      },
    },

  "status_info": [

  {
  "fees_aed": 0,
  "status_id": "019b2b37-c501-422b-b036-d1c61ae542bd",
  "entity_time": "2025-12-17T06:49:16+00:00",
  "received_at": "2025-12-17T06:49:16+00:00",
  "status_name": "created_draft",
  "employee_id": "",
  "employee_name":"sca222",
  "entity_internal_status": "created_draft"
},

{
  "fees_aed": 0,
  "status_id": "019b2b37-c501-422b-b036-d1c61ae542bd",
  "entity_time": "2025-12-17T06:55:16+00:00",
  "received_at": "2025-12-17T06:55:16+00:00",
  "status_name": "inprogress_by_customer",
  "employee_id": "",
  "employee_name":"",
  "entity_internal_status": "In Progress"
},

{
  "fees_aed": 0,
  "status_id": "019b2b37-c501-422b-b036-d1c61ae542bd",
  "entity_time": "2025-12-17T06:56:16+00:00",
  "received_at": "2025-12-17T06:56:16+00:00",
  "status_name": "inprogress_by_entity",
  "employee_id": "",
    "employee_name":"",
  "entity_internal_status": "In Progress"
},
{
  "fees_aed": 0,
  "status_id": "019b2b37-c501-422b-b036-d1c61ae542bd",
  "entity_time": "2025-12-17T06:59:16+00:00",
  "received_at": "2025-12-17T06:59:16+00:00",
  "status_name": "closed_approved",
  "employee_id": "",
    "employee_name":"",
  "entity_internal_status": "closed_approved"
}
  ]
    }