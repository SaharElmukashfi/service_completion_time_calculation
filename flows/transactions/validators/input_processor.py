"""Process and format input transaction data."""

from typing import Any, Dict, Set


def process_input(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process and format transaction input data.

    Args:
        payload: Raw transaction data

    Returns:
        Dictionary containing:
            - status_info: List of status rows with transaction_data and service_id attached
            - status_flags: Dictionary of boolean flags for various status conditions
            - channel_id: Transaction channel identifier
    """
    transaction_data = payload["transaction_data"]
    channel_id = payload["transaction_channel_id"]
    status_rows = payload.get("status_info", [])
    service_info = payload.get("service_info") or {}
    service_id = service_info.get("service_id")

    # Sort status rows by entity_time and received_at
    status_rows_sorted = sorted(
        status_rows, key=lambda row: (row.get("entity_time"), row.get("received_at"))
    )

    # Attach transaction_data and service_id to each status row
    status_info_output = [
        {
            **row,
            "transaction_data": transaction_data,
            "service_id": service_id,
        }
        for row in status_rows_sorted
    ]

    # Define all possible statuses
    status_list = [
        "created_by_entity",
        "created_draft",
        "submitted",
        "inprogress_by_customer",
        "inprogress_by_entity",
        "closed_rejected",
        "closed_approved",
        "cancelled_by_customer",
        "reopened_customer",
        "reopened_entity",
        "created_by_external_entity", #add created_by_external_entity to status list
    ]

    # Collect unique status names
    status_names: Set[str] = {row["status_name"] for row in status_rows_sorted}

    # Build status flags
    status_flags = {f"has_{status}": (status in status_names) for status in status_list}

    # Combined "created" flag
    status_flags["has_created"] = (
        status_flags["has_created_by_entity"] or status_flags["has_created_draft"]
    )

    # Check for employee data
    status_flags["has_emp"] = any(
        row.get("employee_id") not in ("", None)  or row.get("employee_name") not in ("", None) # update to include employee_name for employee validation
        for row in status_rows_sorted
    )
    
    # add employee name
    status_flags["emp_names"] = {
        str(row.get("employee_name")).strip().lower()
        for row in status_rows_sorted
        if str(row.get("employee_name") or "").strip()
    }

    # Check for fees
    status_flags["has_fee"] = any(
        (row.get("fees_aed") or 0) > 0 for row in status_rows_sorted
    )

    # Special case flags
    # update submitted canceled to allow draft and inprogress_by_customer
    status_flags["has_submitted_cancelled_only"] = status_names in (
    {
        "submitted",
        "cancelled_by_customer",
    },
    {
        "created_draft",
        "submitted",
        "cancelled_by_customer",
    },
    {
        "created_draft",
        "submitted", "inprogress_by_customer", "cancelled_by_customer",
    },
    {
        "submitted", "inprogress_by_customer", "cancelled_by_customer",
    },
)
    status_flags["has_cancelled_by_customer_with_status_other_than_draft"] = (
    "cancelled_by_customer" in status_names
    and len(status_names) > 1
    and status_names not in (
        {"created_draft", "cancelled_by_customer"},
        {"created_by_entity", "cancelled_by_customer"},
        {"created_by_external_entity", "cancelled_by_customer"}, #check with asma
    )
)

    status_flags["has_start_inprogress_by_customer_rejected"] = status_names in (
        {"created_draft","inprogress_by_customer","closed_rejected"},
        {"created_draft", "submitted","inprogress_by_customer","closed_rejected"},
        {"submitted","inprogress_by_customer","closed_rejected"},
        
    )
    status_flags["has_draft_rejected_only"] = status_names == {
        "created_draft",
        "closed_rejected",
    }

    status_flags["has_draft_cancelled_only"] = status_names == {
        "created_draft",
        "cancelled_by_customer",
    }
    status_flags["has_external_cancelled_only"] = status_names == {
        "created_by_external_entity",
        "cancelled_by_customer",
    }

    return {
        "status_info": status_info_output,
        "status_flags": status_flags,
        "channel_id": channel_id,
    }
