import json

updated_transaction_payload = '''
 {
    "transaction_data": "01a230d4-6900-438a-a017-73a2a2a6d6e4",
    "entity_time_spent": 1.266,
    "transaction_channel_id": "online_services",
    "entity_id": "cd9fac71-fe06-4dca-b407-3a285cbdd475",
    "token_info": [
        {
            "token": "01a230d4-6b24-4a27-a10f-eb0ebb8dacf8",
            "token_created_at": "2026-12-01T08:59:17.168801+00:00",
            "token_channel_id": "online_services",
            "token_stage_type": "application",
            "token_subservice": null
        }
    ],
    "service_info": {},
    "status_info": [
        {
            "status_id": "01a230d4-699b-4666-aa12-172cd47d4f4e",
            "received_at": "2026-12-01T08:59:16.616+00:00",
            "entity_time": "2026-12-01T08:59:16.459+00",
            "status_name": "created_draft",
            "entity_internal_status": "Draft",
            "employee_id": null,
            "employee_name": null,
            "fees_aed": 0
        },
        {
            "status_id": "01a230d4-c4ae-43fe-81f5-db06f83146f3",
            "received_at": "2026-12-01T08:59:39.921+00:00",
            "entity_time": "2026-12-01T08:59:39.551+00",
            "status_name": "submitted",
            "entity_internal_status": "Completed",
            "employee_id": null,
            "employee_name": null,
            "fees_aed": 0
        },
        {
            "status_id": "01a230d4-c874-4de7-ba84-8b77c106cf39",
            "received_at": "2026-12-01T08:59:40.901+00:00",
            "entity_time": "2026-12-01T08:59:40.817+00",
            "status_name": "closed_approved",
            "entity_internal_status": "Completed",
            "employee_id": null,
            "employee_name": null,
            "fees_aed": 0
        }
    ]
}
'''


updated_transaction_payload = json.loads(updated_transaction_payload)

print(updated_transaction_payload)