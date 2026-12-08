"""Validate distinct fee values."""

from typing import Any, Dict, List


def validate_distinct_fee(
    status_info: List[Dict[str, Any]], channel_id: str
) -> Dict[str, Any]:
    """
    Validate that all positive fee values are distinct (no duplicates).

    Args:
        status_info: List of status records
        channel_id: Transaction channel identifier

    Returns:
        Dictionary with:
            - distinct_fee_result: bool or None (None for service_center or no positive fees)
    """
    fees_list: List[float] = []
    positive_count = 0
    distinct_fee = True

    for row in status_info:
        fee = row.get("fees_aed") or 0

        if fee > 0:
            positive_count += 1

            # Manual uniqueness check
            for value in fees_list:
                if fee == value:
                    distinct_fee = False
                    break

            if not distinct_fee:
                break

            fees_list.append(fee)

    # Return None is service_center or smart_service_center or when there are no positive fees
    if channel_id in( "service_center" , "smart_service_center" ) or positive_count == 0:
        return {"distinct_fee_result": None}

    return {"distinct_fee_result": distinct_fee}
