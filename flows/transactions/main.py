"""
Transaction Data Quality Validation Pipeline

This module provides a plain Python function for validating transaction data quality.
It performs validation checks on transaction history and computes a final score.
"""

import logging
from typing import Any, Dict

from .validators import (
    compute_transaction_metrics,
    process_input,
    validate_distinct_fee,
    validate_distinct_status,
    validate_service_related,
    validate_status_order,
    validate_token,
)

logger = logging.getLogger(__name__)


def compute_has_fees(has_fees_cp, khadamati_has_fees):
    cp = str(has_fees_cp).lower()
    khadamati = str(khadamati_has_fees).lower()
    if khadamati == "true" and cp == "partial":
        return "partial"
    return khadamati


def compute_is_automated(is_automated_cp, khadamati_is_automated):
    cp = str(is_automated_cp).lower()
    khadamati = str(khadamati_is_automated).lower()
    if khadamati == "false" and cp == "partial":
        return "partial"
    return khadamati


def validate_transaction(transaction_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Main function to validate transaction data quality.

    Args:
        transaction_data: Dictionary containing transaction information with keys:
            - transaction_data: str
            - entity_id: str
            - transaction_channel_id: str (mobile|online_services|service_center|smart_service_center)
            - service_info: dict (optional)
            - token_info: list (optional)
            - status_info: list (optional)
            - entity_time_spent: float (optional)

    Returns:
        Dictionary containing:
            - transaction_data: str
            - status: 'success' or 'error'
            - computations: dict (metrics like total_time, entity_time_spent, etc.)
            - quality: dict (validation results for all checks)
            - error: str (only present if schema validation fails)

    Raises:
        Exception: Any validation errors are raised and not caught
    """

    # Step 1: Validate JSON schema
    logger.info(
        f"Validating schema for transaction: {transaction_data.get('transaction_data')}"
    )

    # if not schema_result.get("is_valid"):
    #     return {
    #         "transaction_data": transaction_data.get("transaction_data"),
    #         "status": "error",
    #         "error": schema_result.get("validation_error", "Schema validation failed"),
    #         "computations": {},
    #         "quality": {},
    #     }

    # Step 2: Process and format input data
    logger.info("Processing input data")
    processed_data = process_input(transaction_data)
    
    
    # computed has_fees and is_automated
    service_info = transaction_data.get("service_info")
    if service_info:
        service_info["updated_has_fees"] = compute_has_fees(
            service_info.get("has_fees_cp"),
            service_info.get("khadamati_has_fees"),
        )
        service_info["updated_is_automated"] = compute_is_automated(
                    service_info.get("is_automated_cp"),
                    service_info.get("khadamati_is_automated"),
                )


        
    status_info = processed_data["status_info"]
    status_flags = processed_data["status_flags"]
    channel_id = processed_data["channel_id"]

    # Step 3: Run validations
    logger.info("Running validations")

    # Compute transaction metrics first (needed for service validation)
    computations = compute_transaction_metrics(status_info)

    # Run all other validations
    status_order = validate_status_order(status_info, channel_id)
    distinct_status = validate_distinct_status(status_info, channel_id)
    distinct_fee = validate_distinct_fee(status_info, channel_id)
    token_validation = validate_token(transaction_data, status_flags)
    service_validation = validate_service_related(
        transaction_data,
        status_flags,
        computations.get("entity_time_spent", 0.0),
    )

    # Step 4: Format final result
    logger.info("Formatting final result")
    final_result = {
        "transaction_data": transaction_data.get("transaction_data"),
        "status": "success",
        "computations": {
            "has_returned_to_customer": computations.get("has_returned_to_customer"),
            "reopened": computations.get("has_reopened"),
            "entity_time_spent": computations.get("entity_time_spent"),
            "total_time": computations.get("total_time"),
            "inprogress_by_customer_count": computations.get(
                "inprogress_by_customer_count"
            ),
            "total_calculated_status_count": computations.get(
                "total_calculated_status_count"
            ),
        },
        "quality": {
            "distinct_status": distinct_status.get("distinct_status_result"),
            "distinct_fee": distinct_fee.get("distinct_fee_result"),
            "status_order": status_order.get("status_order_results"),
            "service_info_provided": service_validation.get("service_info_provided"),
            "fee_validation": service_validation.get("fee_validation"),
            "employee_validation": service_validation.get("employee_validation"),
            "submit_validation": service_validation.get("submit_validation"),
            "entity_intervention_validation": service_validation.get(
                "entity_validation"
            ),
            "entity_time_validation": service_validation.get("actual_time_validation"),
            "token_existence": token_validation.get("token_existence"),
            "token_uniqueness": token_validation.get("token_uniqueness"),
            "channel_match": token_validation.get("channel_match"),
            "subservice_match": token_validation.get("subservice_match"),
        },
    }

    logger.info(
        f"Validation complete for transaction: {transaction_data.get('transaction_data')}"
    )
    return final_result


__all__ = ["validate_transaction"]
