"""Validate status order transitions."""

from typing import Any, Dict, List

# Allowed status transitions
ALLOWED_TRANSITIONS = {
    "created_draft": [
        None,
        "created_draft",
        "submitted",
        "inprogress_by_entity",
        "inprogress_by_customer",
        "closed_approved",
        "cancelled_by_customer",
        "closed_rejected",
    ],
    "created_by_entity": [
        None,
        "created_by_entity",
        "inprogress_by_entity", # update order for created_by_external_entity to allow inprogress_by_entity 
        "inprogress_by_customer",
        "closed_approved",
        "cancelled_by_customer",
        "closed_rejected",
    ],
    "submitted": [
        None,
        "submitted",
        "inprogress_by_customer",
        "inprogress_by_entity",
        "closed_approved",
        "closed_rejected",
        "cancelled_by_customer",
    ],
    "inprogress_by_entity": [
        None,
        "inprogress_by_entity",
        "inprogress_by_customer",
        "closed_approved",
        "closed_rejected",
        "cancelled_by_customer",
    ],
    "inprogress_by_customer": [
        None,
        "submitted",
        "inprogress_by_customer",
        "inprogress_by_entity",
        "closed_approved",
        "closed_rejected",
        "cancelled_by_customer",
    ],
    "closed_approved": [None, "closed_approved", "reopened_entity", "reopened_customer"],
    "closed_rejected": [
        None,
        "closed_rejected",
        "reopened_entity",
        "reopened_customer",
    ],
    "cancelled_by_customer": [None, "cancelled_by_customer", "reopened_customer"],
    "reopened_entity": [
        None,
        "reopened_entity",
        "inprogress_by_entity",
        "inprogress_by_customer",
        "closed_approved",
        "closed_rejected",
    ],
    "reopened_customer": [
        None,
        "reopened_customer",
        "inprogress_by_entity",
        "inprogress_by_customer",
        "closed_approved",
        "closed_rejected",
        "cancelled_by_customer",
    ],
    "created_by_external_entity": [
        None,
        "created_by_external_entity",
        "inprogress_by_entity",
        "inprogress_by_customer",
        "closed_approved",
        "closed_rejected",
        "cancelled_by_customer",
    ],
}


def validate_status_order(
    status_info: List[Dict[str, Any]], channel_id: str
) -> Dict[str, Any]:
    """
    Validate that status transitions follow allowed patterns.

    Args:
        status_info: List of status records
        channel_id: Transaction channel identifier

    Returns:
        Dictionary with:
            - status_order_results: bool or None (None for service_center)
    """
    if channel_id == "service_center":
        return {"status_order_results": None}

    statuses = [row.get("status_name") for row in status_info]
    is_valid_order = True

    for i in range(len(statuses) - 1):
        current = statuses[i]
        next_status = statuses[i + 1]
        allowed = ALLOWED_TRANSITIONS.get(current, [])

        if next_status not in allowed:
            is_valid_order = False
            break

    return {"status_order_results": is_valid_order}
