"""JSON Schema validation for transaction data."""

from typing import Any, Dict

import jsonschema_rs

TRANSACTION_SCHEMA = {
    "type": "object",
    "required": [
        "transaction_data",
        "entity_id",
        "transaction_channel_id",
        "service_info",
        "token_info",
    ],
    "properties": {
        "transaction_data": {"type": "string"},
        "entity_id": {"type": "string"},
        "transaction_channel_id": {
            "type": "string",
            "enum": [
                "mobile",
                "online_services",
                "service_center",
                "smart_service_center",
            ],
        },
        "entity_time_spent": {"type": ["number", "null"]},
        "token_info": {"type": ["array", "null"]},
        "service_info": {
            "type": ["object", "null"],
            "properties": {
                "completion_time": {"type": "number"},
                "is_automated_cp": {
                    "type": "string",
                    "enum": ["true", "false", "partial"],
                },
                "has_fees_cp": {"type": "string", "enum": ["true", "false", "partial"]},
            },
        },
        "status_info": {"type": ["array", "null"], "maxItems": 25},
    },
    "additionalProperties": True,
}


# Reusable validator object
validator = jsonschema_rs.validator_for(TRANSACTION_SCHEMA)
