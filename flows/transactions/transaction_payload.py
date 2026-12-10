import json

updated_transaction_payload = '''

{
    "transaction_data": "019b2b11-f878-4e32-9c61-50952daa1d6d",
    "entity_time_spent": 0,
    "transaction_channel_id": "mobile",
    "entity_id": "c814cf11-56ea-4d22-a5e0-f286dd49de9b",
    "token_info": [
        {
            "token": "019b2b25-8c5b-43d9-8383-12df79a58cb5",
            "token_created_at": "2025-12-17T07:10:39.716806+00:00",
            "token_channel_id": "mobile",
            "token_stage_type": "application",
            "token_subservice": "0199bdb0-340a-4483-aa2e-60262a124581"
        }
    ],
    "service_info": {
        "service_id": "0199bdb0-340a-4483-aa2e-60262a124581",
        "has_fees_cp": "true",
        "khadamati_has_fees": "true",
        "is_automated_cp": "true",
        "khadamati_is_automated": "true",
        "completion_time": 1209600,
        "service_target_config": {
            "default": {
                "end_status": [
                    "closed_approved",
                    "closed_rejected",
                    "cancelled_by_customer"
                ],
                "start_status": [
                    "submitted"
                ],
                "completion_time": 1209600,
                "included_public_holidays": [
                    "2026-12-02",
                    "2026-12-03"
                ],
                "starting_hours": "03:30:00+00",
                "ending_hours": "11:30:00+00",
                "include_weekends": "true"
            }
        }
    },
    "status_info": [
        {
            "status_id": "019b2b11-f923-4530-957f-b98ab421123c",
            "received_at": "2025-12-17T06:49:16.688+00",
            "entity_time": "2025-12-17T06:49:16+00:00",
            "status_name": "created_draft",
            "entity_internal_status": "draft",
            "employee_id": null,
            "employee_name": null,
            "fees_aed": 0
        },
        {
            "status_id": "019b2b37-c572-48f0-9eba-5dc16488f2da",
            "received_at": "2025-12-17T07:30:33.873+00",
            "entity_time": "2025-12-17T07:10:38+00:00",
            "status_name": "inprogress_by_entity",
            "entity_internal_status": "In Progress",
            "employee_id": null,
            "employee_name": null,
            "fees_aed": 0
        },
        {
            "status_id": "019b2b37-c370-4894-876e-b6ea8a3eea68",
            "received_at": "2025-12-17T07:30:33.353+00",
            "entity_time": "2025-12-17T07:10:40+00:00",
            "status_name": "closed_approved",
            "entity_internal_status": "Complete",
            "employee_id": "Instant Service Agent",
            "employee_name": "Instant Service Agent",
            "fees_aed": 0
        }
    ]
}

'''


updated_transaction_payload = json.loads(updated_transaction_payload)

print(updated_transaction_payload)