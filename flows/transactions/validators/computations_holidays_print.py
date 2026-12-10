"""Edit BASE_PAYLOAD and CASES, then run this file to compare holiday metrics.


python -m flows.transactions.validators.computations_holidays_print

Run from any directory:
    python /workspace/data_quality_and_calculation_modules/service-observatory-data/flows/transactions/computations_holidays_print.py

Durations are seconds (and hours). None means no duration could be calculated.
Dates use each timestamp's UTC offset; holidays use YYYY-MM-DD.
"""
from copy import deepcopy
from datetime import datetime

from flows.transactions.validators.computations_holidays import (
    compute_transaction_metrics,
)

# BASE_PAYLOAD.
BASE_PAYLOAD = {
    "transaction_data": "holiday-review",
    "service_info": {
        "service_id": "service_id",
        "service_target_config": {
            "default": {
                "start_status": ["submitted"],
                "end_status": ["closed_approved", "closed_rejected", "cancelled_by_customer"],
                "include_weekends": "true",  # Calculator expects strings, not booleans.
                "included_public_holidays": [],
                "workday_start": "03:30:00+00",
                "workday_end": "11:30:00+00",
                "completion_time": 0,
            }
        },
    },
    "status_info": [
        {"status_name": "submitted", "entity_time": "2026-12-17T01:00:00+00"},
        {"status_name": "inprogress_by_customer", "entity_time": "2026-12-17T04:30:00.00+00"},
        {"status_name": "inprogress_by_entity", "entity_time": "2026-12-17T05:30:00.00+00"},
        {"status_name": "closed_approved", "entity_time": "2026-12-21T12:30:00+00:00"},
    ],
}

# Each case starts from a fresh copy of BASE_PAYLOAD.
# config: overrides service_target_config.default; service_info: other service fields.
# status_names: replace ALL row names (one per row); status_info: replace ALL rows.
# weekend_days: Monday=0 ... Sunday=6. Omitted fields keep the base values.
CASES = [
    {"name": "original payload"},
    
    
    {"name": "no working HRS",
     "config": {"include_weekends": "false", "workday_start": "00:00:00+00","workday_end": "23:59:59.999999+00"}},
        
        
    {"name": "Exclude Weekends", 
        "config": {"include_weekends": "false","included_public_holidays": []}},

    {"name": "Exclude Weekends + holiday", 
        "config": {"include_weekends": "false", "included_public_holidays": ["2026-12-18"]}},
    
    {"name": "Include Weekends +  holiday", 
        "config": {"include_weekends": "true","included_public_holidays": ["2026-12-18"]}},
        
    {"name": "Exclude Weekends + Holiday on weekend", 
        "config": {"include_weekends": "false", 
                   "included_public_holidays": ["2026-12-19"]}},
    
    {"name": "no_inprogress_by_customer", 
        "status_names": ["submitted", "inprogress_by_entity", "inprogress_by_entity", "closed_approved"]},
    
    {"name": "Exclude Weekends + draft_in_middle", 
        "config": {"include_weekends": "false","included_public_holidays": []},
        "status_names": ["submitted", "created_draft", "inprogress_by_customer", "closed_approved"]},
    
        {"name": "Exclude Weekends + draft_as_first_status", 
        "config": {"include_weekends": "false","included_public_holidays": []},
        "status_names": ["created_draft", "submitted", "inprogress_by_customer", "closed_approved"]},
        
    
    {"name": "config start not in payload", 
        "config": {"start_status": ["inprogress_by_customer"]},
        "status_names": ["submitted", "inprogress_by_entity", "inprogress_by_entity", "closed_approved"]
        },
    {"name": "config end not in payload", 
        "config": {"end_status": ["closed_rejected"]},
        "status_names": ["submitted", "inprogress_by_entity", "inprogress_by_entity", "closed_approved"]
        },
]


def build_payload(case):
    payload = deepcopy(BASE_PAYLOAD)
    service = payload["service_info"]
    service.update(deepcopy(case.get("service_info", {})))
    service["service_target_config"]["default"].update(deepcopy(case.get("config", {})))
    if "status_info" in case:
        payload["status_info"] = deepcopy(case["status_info"])
    if "status_names" in case:
        if len(case["status_names"]) != len(payload["status_info"]):
            raise ValueError("status_names must have one name for every status_info row")
        for row, name in zip(payload["status_info"], case["status_names"]):
            row["status_name"] = name
    return payload


def print_table(headers, rows):
    rows = [[str(value) for value in row] for row in rows]
    widths = [max(len(header), *(len(row[i]) for row in rows)) for i, header in enumerate(headers)]
    def line(row):
        return " | ".join(value.ljust(width) for value, width in zip(row, widths))
    print(line(headers))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(line(row))


def duration(value):
    return "None" if value is None else f"{value:g}s ({int(value // 86400)}d {int(value % 86400 // 3600)}h)"


def main():
    results = []
    
    
    print("\nBASE PAYLOAD STATUS: ")
    # Print status table only once
    print_table(["Status", "Entity date"], [
        [row["status_name"], 
         f"{row['entity_time'][:10]} ({datetime.fromisoformat(row['entity_time']).strftime('%A')})"
         ]
        for row in BASE_PAYLOAD["status_info"]
    ])
    
    
    # config = BASE_PAYLOAD["service_info"]["service_target_config"]["default"]

#     print("\nBASE CONFIGURED: ")
#     print(
#         f"start_conf={config['start_status']} | "
#         f"end_conf={config['end_status']} | "
#         # f"include_weekends={config['include_weekends']} | "
#         # f"holidays={config['included_public_holidays']}"
# )
    
    for case in CASES:
        payload = build_payload(case)

        result = compute_transaction_metrics(
            payload,
            weekend_days=case.get("weekend_days", (5, 6))
)
        results.append([
            case["name"], 
            duration(result["entity_time_spent"]),
            duration(result["total_time"]),
            result["inprogress_by_customer_count"], result["has_returned_to_customer"],
            result["has_reopened"], result["total_calculated_status_count"],
            result["quality_start_status_exists_in_payload"], result["quality_end_status_exists_in_payload"],
        ])
        
    print("\nCALCULATION RESULTS (for review)")
    print_table(["Case", "Entity", "Total", "Customer count", "Returned", "Reopened", "Status count",
                 "transaction has_start", "transaction has_end"], results)


if __name__ == "__main__":
    main()
