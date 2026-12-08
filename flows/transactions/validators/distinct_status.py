"""Validate distinct (non-repeating) statuses."""

from typing import Any, Dict, List, Optional

# Services with closed_approved exceptions
CLOSED_APPROVED_EXCEPTIONS = {
    "9b8adef2-0581-43b1-bf7f-a6a943686823",
    "9b9785cd-8f9d-41c2-a353-57535c86ef70",
    "9dbd4535-6cff-4ebb-982b-c97c10b42811",
}

# Statuses that should not repeat sequentially
NO_REPEAT_STATUSES = {
    "cancelled_by_customer",
    "closed_approved",
    "closed_rejected",
    "submitted",
    "created_by_external_entity",
    "created_by_entity",
    "reopened_entity",
    "reopened_customer",
}


def check_sequential_duplicates(
    status_list: List[str], service_id: Optional[str]
) -> bool:
    """
    Check for invalid sequential duplicate statuses.

    Args:
        status_list: List of status names in order
        service_id: Service identifier (for exceptions)

    Returns:
        True if no invalid duplicates found, False otherwise
    """
    index = 1
    length = len(status_list)

    while index < length:
        current_status = status_list[index]
        previous_status = status_list[index - 1]

        if current_status == previous_status and current_status in NO_REPEAT_STATUSES:
            # Special exception for closed_approved
            if (
                current_status == "closed_approved"
                and service_id in CLOSED_APPROVED_EXCEPTIONS
            ):
                repeat_count = 2
                next_index = index + 1

                while (
                    next_index < length and status_list[next_index] == "closed_approved"
                ):
                    repeat_count += 1
                    next_index += 1

                return repeat_count == 2

            return False

        index += 1

    return True


def validate_distinct_status(
    status_info: List[Dict[str, Any]], channel_id: str
) -> Dict[str, Any]:
    """
    Validate that critical statuses don't repeat sequentially.

    Args:
        status_info: List of status records
        channel_id: Transaction channel identifier

    Returns:
        Dictionary with:
            - distinct_status_result: bool or None (None for service_center)
    """
    if channel_id == "service_center":
        return {"distinct_status_result": None}

    service_id = status_info[0].get("service_id") if status_info else None
    status_list = [row["status_name"] for row in status_info]

    distinct_status_result = check_sequential_duplicates(
        status_list=status_list,
        service_id=service_id,
    )

    return {"distinct_status_result": distinct_status_result}
