"""Service-related validation rules."""
from typing import Any, Dict

# Service exceptions for various validation rules
FEE_VALIDATION_EXCEPTIONS = {
    "52e30c18-61e8-4ddf-8c49-2effebba96d6",
    "b3bd0795-84e1-413a-8b71-ea7e1c016432",
    "f769013f-3541-4ad3-aaea-5e4f4b552ae6",
    "0f4bb331-5689-42ad-b285-01934981a45d",
    "1181a03d-9b48-409f-b02c-6efba166096b",
    "179bfdb2-b282-46e9-835f-db2ecf15cf6c",
    "7f9153bf-b01f-4095-8236-37cd5b15078d",
}

## updating employee validation exceptions to null because it's third party employee not entity employee
EMPLOYEE_VALIDATION_EXCEPTIONS_NULLS = {
    "dc8ea86d-097c-462b-8b9e-cdb6ff570d21",
    "87a08ba9-84f2-4e6d-b269-85f8c549b185",
    "be5b80bb-865c-4d2d-8ea6-4239e3b29e5c",
    # adding moet service exception "Email subject: MOET - Employees Exception 5 OCT 2026"
    "019d8537-523f-48ae-830f-bbbf049ee49a",
    "019da943-aac9-49e7-bc66-fbe861fb7e8a",
    "019d8537-5251-46c7-8882-505058412a6b",
    "019d6274-739c-433a-ad73-aea21d75b01c",
    "019d6274-72b6-480a-a2a1-1cc635a632e5",
    "019d6274-7364-4480-9771-5d3b1c79d1a8",
    "c9828565-7244-4ea0-87b4-3c59efc27c2d",
    "019d6274-7374-4e07-a210-e3cba212143b",
    "019d6274-7306-4f5b-9bb5-6ec78429b308",
    "019d6274-7354-4efc-b5a5-76904d2a1414",
    "019d6274-738a-4274-9664-1368c649ba17",
    "019d6274-727a-4225-9506-8d30b52cb412",
    "019d6274-7344-4320-a9dc-536da24aaa57",
    "019d8537-529c-4d63-b2e2-61ba08e552c2",
    "019d8537-52bc-4553-8ad3-a400364db9f2",
    "019d8537-52ac-45a3-af27-ed7ae1e582b4",
    "ae683975-47d0-48da-b55f-866f3a6468e5",
    "b3634587-d19f-4d7e-86a6-4ef54b52c5ca",
    "67af071e-360d-4036-8b72-0cca8933591f",
    "019d9028-f0df-4bd5-a891-8558caeca5cb",

   
}

SERVICES_START_WITH_INPROGRESS_BY_CUSTOMER = { # updating name for better alignment
    "40a65136-0335-4efd-ab88-1e36ce774f63",
    "3ef223fe-fdb4-45bc-b80a-7e515d57e46d",
    "b1c9f90f-6b21-44a3-b480-471fecc60aef",
    "8024eab5-dade-4c8f-b5af-ba1db9ca1617",
}

## adding entity intervention exceptions for services that are just submit then closed with employee
ENTITY_ENTERVENTION_EXCEPTIONS_NULLS = {
"8636f6d3-ceda-45b1-bd94-a87936ee09ca",
"0423c31d-62aa-4064-a962-66df325ede94",
"01b478a8-3438-4e1a-bc3f-6df2044dd88b",
"15051e44-ce61-4204-855d-758bc4fc0a2c",
"e7ab5984-995f-4e33-b179-0d5530b91658",
 "018e2be2-63d9-4c67-9996-19ce60cc5412", # no_inprogress_by_entity employees update with closed_approved
}



## adding not automated service exceptions list thats acctual time is secs because its just updating information
COMPLETION_TIME_EXCEPTIONS_NULLS = { 
"8636f6d3-ceda-45b1-bd94-a87936ee09ca",
"87a08ba9-84f2-4e6d-b269-85f8c549b185",
"04c04ef8-9316-421d-ab6b-1786e3786604",
"0423c31d-62aa-4064-a962-66df325ede94",
"01b478a8-3438-4e1a-bc3f-6df2044dd88b",
"b9a3e3ed-eeb4-431d-9a9b-cc1ab6d2c073",
"15051e44-ce61-4204-855d-758bc4fc0a2c",
"e7ab5984-995f-4e33-b179-0d5530b91658",
"5e7b5ec0-de9f-42c7-8d1c-ca0fe21c8273",
"06c7bd8a-fb48-4a64-a24c-78031ea9eed8",
"05c75b28-d43a-434b-b14b-fbaadb447b49",
"6aeac485-11fc-4d19-90a4-5b9a08d9d371",
"4e608b5a-5bad-48f1-935d-00895da61bdc",
"b19dbe9c-2ef9-4ed2-826b-7116bab17ffa",
"00dd5a03-fd56-44fa-9fc7-c17ce4a444b6",
"1e189cd6-804d-4a24-8d8f-d3f7bb473d4e"
}

def validate_service_related(
    payload: Dict[str, Any], status_flags: Dict[str, bool], entity_time_spent: float
) -> Dict[str, Any]:
    """
    Validate service-related business rules.

    Validates:
    - Service info provided
    - Fee validation (based on service config)
    - Employee validation (based on automation level)
    - Submit validation
    - Entity intervention validation
    - Entity time validation

    Args:
        payload: Transaction data
        status_flags: Dictionary of status flags from input processor
        entity_time_spent: Computed entity time in seconds

    Returns:
        Dictionary with validation results for each check
    """
    service_info = payload.get("service_info")
    transaction_channel = payload.get("transaction_channel_id")

    # Determine if service_info was provided appropriately
    service_info_provided = (
        None
        if transaction_channel in ("service_center", "smart_service_center")
        else False
        if transaction_channel in ("online_services", "mobile") and not service_info
        else "continue"
    )

    # If service_info is not provided or is service center, skip detailed validation
    if service_info_provided != "continue":
        return {
            "entity_actual_time": entity_time_spent,
            "service_id": None,
            "service_info_provided": service_info_provided,
            "fee_validation": None,
            "employee_validation": None,
            "entity_validation": None,
            "submit_validation": None,
            "actual_time_validation": None,
        }

    # Extract service configuration
    service_id = service_info.get("service_id")
    updated_has_fees = str(service_info.get("updated_has_fees", "")).lower() #update with the new computed has_fees
    updated_is_automated = str(service_info.get("updated_is_automated", "")).lower() #update with the new computed is_automated

    # Extract status flags
    has_fee = status_flags.get("has_fee", False)
    has_emp = status_flags.get("has_emp", False)
    emp_names = status_flags.get("emp_names", set()) 
    has_submit = status_flags.get("has_submitted", False)
    has_inprogress_by_entity = status_flags.get("has_inprogress_by_entity", False)
    has_created_by_entity = status_flags.get("has_created_by_entity", False)
    has_inprogress_by_customer = status_flags.get("has_inprogress_by_customer", False)
    has_submitted_cancelled_only = status_flags.get(
        "has_submitted_cancelled_only", False
    )
    has_cancelled_by_customer_with_status_other_than_draft = status_flags.get("has_cancelled_by_customer_with_status_other_than_draft", False)
    has_draft_rejected_only = status_flags.get("has_draft_rejected_only", False)
    has_draft_cancelled_only = status_flags.get("has_draft_cancelled_only", False) #adding draft_cancelled
    has_external_cancelled_only = status_flags.get("has_external_cancelled_only", False) #adding externalentity_cancelled
    has_created_by_external_entity = status_flags.get("has_created_by_external_entity", False) #adding external_entity
    has_cancelled_by_customer = status_flags.get("has_cancelled_by_customer", False) #adding cancelled_by_customer
    has_start_inprogress_by_customer_rejected = status_flags.get("has_start_inprogress_by_customer_rejected", False) #adding start_inprogress_by_customer_rejected  

    # Fee validation
    fee_validation = (
        None
        if service_id in FEE_VALIDATION_EXCEPTIONS or updated_has_fees == "partial" or has_cancelled_by_customer_with_status_other_than_draft==True  
        else not (
            (
            # If fees are required but not present, fail validation unless below was the status condition 
                updated_has_fees == "true"
                and not has_fee 
                and not has_draft_rejected_only
                and not has_draft_cancelled_only
                and not has_external_cancelled_only
            )
            or (updated_has_fees == "false" and has_fee)
            # There should be no fees for incompleted transaction.
            or (has_fee and (has_draft_rejected_only or has_draft_cancelled_only or has_external_cancelled_only))
        )
    )

    # Submit validation #updating correct logic
    if service_id in SERVICES_START_WITH_INPROGRESS_BY_CUSTOMER:
        # Use inprogress_by_customer instead of submit
        submit_validation = not (
                has_submit
                or ( not has_inprogress_by_customer and
                    not has_draft_rejected_only and 
                    not has_draft_cancelled_only )     
        )
    else:
        # external entity should not have submit status
        if has_submit and has_created_by_external_entity :
                submit_validation = False       
        # Automated or partially automated services
        elif updated_is_automated in ("partial", "true"):
            submit_validation = None
        
        else: 
            submit_validation = not (
            not has_submit
            and not has_created_by_entity
            and not has_draft_rejected_only
            and not has_draft_cancelled_only
            and not has_created_by_external_entity)

    # Entity intervention validation # update rule to be null when has_cancelled_by_customer and customer_rejected
    entity_validation = (
        None
        if updated_is_automated == "partial" or has_start_inprogress_by_customer_rejected ==True or
        service_id in ENTITY_ENTERVENTION_EXCEPTIONS_NULLS or has_cancelled_by_customer==True  
        else not (
            (updated_is_automated == "true" and has_inprogress_by_entity)
            or (
                updated_is_automated == "false"
                and not has_inprogress_by_entity
                and not has_draft_rejected_only
            )
        )
    )

    # Actual time validation # update with has cancelled
    actual_time_validation = (
        None
        if updated_is_automated == "partial" or has_cancelled_by_customer==True  or  
        service_id in COMPLETION_TIME_EXCEPTIONS_NULLS or ("call center department" in emp_names )
        else not (
            (updated_is_automated == "true" and entity_time_spent > 60)
            or (
                updated_is_automated == "false"
                and entity_time_spent <= 60
                and not has_draft_rejected_only
            )
        )
    )

    # Employee validation
    if service_id in EMPLOYEE_VALIDATION_EXCEPTIONS_NULLS or updated_is_automated == "partial" or has_cancelled_by_customer_with_status_other_than_draft==True :
        employee_validation = None
    else:
        employee_validation = not (
            (updated_is_automated == "true" and has_emp)
            or (
                updated_is_automated == "false"
                and not has_emp
                and not has_draft_cancelled_only
                and not has_draft_rejected_only
                and not has_external_cancelled_only
            )
            or (
                updated_is_automated == "false"
                and has_emp
                and ( has_draft_rejected_only or has_draft_cancelled_only or has_external_cancelled_only) #update submitted_cancelled_only with emp to be true
            )
        )

    return {
        "entity_actual_time": entity_time_spent,
        "service_id": service_id,
        "service_info_provided": True,
        "fee_validation": fee_validation,
        "employee_validation": employee_validation,
        "entity_validation": entity_validation,
        "submit_validation": submit_validation,
        "actual_time_validation": actual_time_validation,
    }