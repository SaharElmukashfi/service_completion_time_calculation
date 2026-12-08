"""Compute transaction metrics and time calculations."""

from datetime import datetime
from typing import Any, Dict, List

# Statuses to ignore in entity time calculation
STATUS_IGNORED = {
    "created_draft",
    "created_by_entity",
    "created_by_external_entity",
    "inprogress_by_customer",
}

# Draft statuses
STATUS_DRAFT = {
    "created_draft",
    "created_by_entity",
    "created_by_external_entity",
}

# Closure statuses
CLOSURE_STATUSES = {
    "closed_rejected",
    "closed_approved",
    "cancelled_by_customer",
}

# Reopened statuses
REOPENED_STATUSES = {
    "reopened_customer",
    "reopened_entity",
}


def compute_transaction_metrics(status_info: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Compute various metrics for the transaction based on status history.

    Calculates:
    - Total time from start to closure
    - Entity time spent (excluding customer-facing and draft statuses)
    - Count of returns to customer
    - Whether transaction was reopened
    - Total number of statuses counted

    Args:
        status_info: List of status records with entity_time and status_name

    Returns:
        Dictionary with computed metrics
    """
    transaction_id = status_info[0]["transaction_data"] if status_info else None

    # Filter out draft statuses and parse timestamps
    rows = []
    for row in status_info:
        if row["status_name"] in STATUS_DRAFT:
            continue

        entity_time = datetime.fromisoformat(row["entity_time"])
        rows.append((entity_time, row["status_name"]))

    # Cut at first closure (inclusive)
    for index, (_, status_name) in enumerate(rows):
        if status_name in CLOSURE_STATUSES:
            rows = rows[: index + 1]
            break

    # Analyze status patterns
    has_returned_to_customer = False
    has_reopened = False
    inprogress_by_customer_count = 0

    for _, status_name in rows:
        if status_name == "inprogress_by_customer":
            has_returned_to_customer = True
            inprogress_by_customer_count += 1
        if status_name in REOPENED_STATUSES:
            has_reopened = True

    # Calculate time metrics
    total_time = 0.0
    entity_time_spent = 0.0

    for i in range(len(rows) - 1):
        current_time, current_status = rows[i]
        next_time, _ = rows[i + 1]

        delta = (next_time - current_time).total_seconds()
        total_time += delta

        if current_status not in STATUS_IGNORED:
            entity_time_spent += delta

    return {
        "transaction_data": transaction_id,
        "total_time": total_time,
        "entity_time_spent": entity_time_spent,
        "inprogress_by_customer_count": inprogress_by_customer_count,
        "has_returned_to_customer": has_returned_to_customer,
        "has_reopened": has_reopened,
        "total_calculated_status_count": len(rows),
    }
