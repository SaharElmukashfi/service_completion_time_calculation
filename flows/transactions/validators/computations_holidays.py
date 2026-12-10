"""Update Compute transaction metrics and time calculations with holidays and new rules."""

from datetime import datetime, time, timedelta
from typing import Any, Dict  # noqa: UP035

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

'''
- defined_public_holidays
Public holidays that recur on the same date every year. store each date as (month, day).
Example: UAE National Day holidays on December 2 and 3.
add frozenset({(12, 2), (12, 3)})

- other_public_holidays
Additional public holidays that apply only in a specific year. store each date as a "YYYY-MM-DD" string.
Example: In 2026, the National Day holiday was extended through Friday, December 4.
add ["2026-12-04"] so the extension applies only to 2026.

''' 

defined_public_holidays = frozenset()  

other_public_holidays = []  # Example: ["2026-12-04"]


def _eligible_seconds(
    start_time,
    end_time,
    include_weekends,
    weekend_days,
    included_public_holidays=(),
    working_hours=None,
):
    """
    Split intervals at local midnight; overlapping exclusions count once.
    The function processes the interval one calendar day at a time,
    because one day might be eligible while the next is a holiday or weekend.
    if a day is both a weekend and a holiday, its time is skipped.
    The code does not subtract that time twice.
    """
    current_time = start_time
    computed_seconds = 0.0

    # Whenever the function finds an eligible portion of time, it adds its seconds to this variable
    
    while current_time < end_time:
        calender_day = current_time.date()
        next_midnight = datetime.combine(
            calender_day
            + timedelta(
                days=1
            ),  # creates timestamp for midnight at the beginning of the next day.
            time.min,  # Choose midnight: 00:00:00, the earliest time of day. will be replaced with actual working hours if provided.
            tzinfo=current_time.tzinfo,
        )
        boundary = min(end_time, next_midnight)  
        # boundary determines where the current portion ends: either at the next midnight or at interval time, whichever comes first.

        is_public_holiday = (
            calender_day.month,
            calender_day.day,
        ) in defined_public_holidays or calender_day.isoformat() in other_public_holidays
        holiday_is_eligible = (
            not is_public_holiday or calender_day.isoformat() in included_public_holidays
        )
        if holiday_is_eligible and (
            include_weekends or calender_day.weekday() not in weekend_days):
            eligible_start = current_time
            eligible_end = boundary
            
            if working_hours is not None:
                opening, closing = working_hours
                eligible_start = max(
                    eligible_start,
                    datetime.combine(calender_day, opening, tzinfo=current_time.tzinfo),
                )
                eligible_end = min(
                    eligible_end,
                    datetime.combine(calender_day, closing, tzinfo=current_time.tzinfo),
                )

            if eligible_start < eligible_end:
                computed_seconds += (eligible_end - eligible_start).total_seconds()
                
        current_time = boundary
    return computed_seconds


def compute_transaction_metrics(
    payload: Dict[str, Any],
    *,
    weekend_days=(5, 6),
) -> Dict[str, Any]:
    """
     Compute various metrics for the transaction based on
     status history and service_target_config.


     Calculates:
     - Total time from start_time to closure
     - Entity time spent (excluding customer-facing and draft statuses)
         Only the first completed lifecycle is counted.
         Weekday numbers are Monday=0 through Sunday=6 excluded based on the flag.

    - if two start statuses are present, the calculation starts at the first matching status chronologically—either submitted or inprogress_by_entity.

     Other metrics use the selected status records.
     - Count of returns to customer
     - Whether transaction was reopened
     - Total number of statuses counted
     - Duration is None if a configured start or end status is missing.

     Args:
         status_info: List of status records with entity_time and status_name
         and service_target_config for holidays and weekend_time rules.

        January 1 and December 2,3 recur every year.
        Additional exclusions may be supplied in public_holidays.
        Dates in included_public_holidays (YYYY-MM-DD) override holiday exclusions, but not excluded weekends.
        
        implement the default working hours as 07:30 to 15:30. unless entity request to adjust their service working hours.

     Returns:
         Dictionary with computed metrics

    """
    
    config = (payload.get("service_info") or {}).get("service_target_config", {}).get("default", {})
    start_statuses = config.get("start_status", [])
    end_statuses = config.get("end_status", [])
    include_weekends = config.get("include_weekends") == "true"
    included_public_holidays = set(config.get("included_public_holidays", []))

    opening = config.get("workday_start")
    closing = config.get("workday_end")
    working_hours = None

    if opening is not None or closing is not None:
        if opening is None or closing is None:
            raise ValueError("Configure both workday_start and workday_end this shoudbe validate in the configration phase.")

        workday_start = time.fromisoformat(opening)
        workday_end = time.fromisoformat(closing)
        
        if (
            workday_start.tzinfo is None
            or workday_end.tzinfo is None
            or workday_start >= workday_end
        ):
            raise ValueError(
                "Working hours is null starting_hours grater than ending_hours this shoudbe validate in the configration phase."
            )

        working_hours = (workday_start, workday_end)

    # Sort status records by entity time, then received time.
    status_rows = sorted(
        payload.get("status_info", []),
        key=lambda row: (
            datetime.fromisoformat(row["entity_time"]),
            datetime.fromisoformat(row.get("received_at") or row["entity_time"]),
        ),
    )

    # Find the first configured end_Status within the records.
    end_index = next(
        (
            index
            for index, row in enumerate(status_rows)
            if row["status_name"] in end_statuses
        ),
        None,
    )

    # Find the first configured start status.
    start_index = next(
        (
            index
            for index, row in enumerate(status_rows)
            if row["status_name"] in start_statuses
        ),
        None,
    )

    quality_checks = {
        "start_status_exists_in_payload": start_index is not None,
        "end_status_exists_in_payload": end_index is not None,
    }

    if end_index is None:
        return {
            "transaction_data": payload.get("transaction_data"),
            "total_time": None,
            "entity_time_spent": None,
            "inprogress_by_customer_count": None,
            "has_returned_to_customer": None,
            "has_reopened": None,
            "total_calculated_status_count": None,
            "quality_start_status_exists_in_payload": quality_checks[
                "start_status_exists_in_payload"
            ],
            "quality_end_status_exists_in_payload": quality_checks[
                "end_status_exists_in_payload"
            ],
        }

    # Counts and flags use all records through the end status.
    selected_statuses = (
        status_rows[: end_index + 1]
    )

    entity_time_spent = None
    total_time = None

    if start_index is not None and start_index <= end_index:
        duration_statuses = selected_statuses[start_index:]
        total_time = _eligible_seconds(
            start_time=datetime.fromisoformat(duration_statuses[0]["entity_time"]),
            end_time=datetime.fromisoformat(duration_statuses[-1]["entity_time"]),
            included_public_holidays=included_public_holidays,
            include_weekends=include_weekends,
            weekend_days=weekend_days,
            working_hours=working_hours,
        )
        
        entity_time_spent = 0.0

        for current_status, next_status in zip(
            duration_statuses,
            duration_statuses[1:],
        ):
            if current_status["status_name"] == "inprogress_by_customer":
                continue
            entity_time_spent += _eligible_seconds(
                start_time=datetime.fromisoformat(current_status["entity_time"]),
                end_time=datetime.fromisoformat(next_status["entity_time"]),
                included_public_holidays=included_public_holidays,
                include_weekends=include_weekends,
                weekend_days=weekend_days,
                working_hours=working_hours,
            )

    inprogress_by_customer_count = sum(
        row["status_name"] == "inprogress_by_customer" for row in selected_statuses
    )

    total_none_draft_status_count = sum(
        row["status_name"] not in STATUS_DRAFT for row in selected_statuses
    )

    return {
        "transaction_data": payload.get("transaction_data"),
        "total_time": total_time,
        "entity_time_spent": entity_time_spent,
        "entity_time_spent_format": (timedelta(seconds=entity_time_spent)
                                     if entity_time_spent is not None
                                     else None),
        
        "inprogress_by_customer_count": inprogress_by_customer_count,
        "has_returned_to_customer": inprogress_by_customer_count > 0,
        "has_reopened": any(
            row["status_name"] in REOPENED_STATUSES for row in selected_statuses
        ),
        "total_calculated_status_count": total_none_draft_status_count,  # len(selected_statuses),
        "quality_start_status_exists_in_payload": quality_checks[
            "start_status_exists_in_payload"
        ],
        "quality_end_status_exists_in_payload": quality_checks[
            "end_status_exists_in_payload"
        ],
    }


from flows.transactions.transaction_payload import updated_transaction_payload

result = compute_transaction_metrics(updated_transaction_payload)


def print_results(result):
    print("## The compution result is: \n")
    for name, value in result.items():
        print(f"{name}: {value}")
        

print_results(result)
