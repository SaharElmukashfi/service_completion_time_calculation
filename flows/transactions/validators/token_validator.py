"""Token validation for transactions."""
# update to check token existence on application stage type and add service exceptions
from collections import defaultdict
from typing import Any, Dict

## adding service exceptions

SERVICE_SHOULD_NOT_HAVE_TOKEN = {"e6b30fe0-b634-49c0-af88-5f604c09b4ec"}

SERVICE_SHOULD_NOT_HAVE_TOKEN_IF_CREATED_BY_ENTITY = {
"8636f6d3-ceda-45b1-bd94-a87936ee09ca",
"04c04ef8-9316-421d-ab6b-1786e3786604",
"0423c31d-62aa-4064-a962-66df325ede94",
"01b478a8-3438-4e1a-bc3f-6df2044dd88b",
"15051e44-ce61-4204-855d-758bc4fc0a2c",
"00dd5a03-fd56-44fa-9fc7-c17ce4a444b6", }



def validate_token(payload: Dict[str, Any], status_flags: Dict[str, bool]) -> Dict[str, Any]:
    """
    Validate token information for the transaction.

    Checks:
    - Token existence
    - Channel match between token and transaction
    - Subservice match
    - Token uniqueness per channel

    Args:
        payload: Transaction data containing token_info

    Returns:
        Dictionary with:
            - token_existence: bool or None
            - channel_match: bool or None
            - subservice_match: bool or None
            - token_uniqueness: bool or None
    """
    transaction_channel = payload.get("transaction_channel_id")
    transaction_subservice = payload.get("service_info", {}).get("service_id")
    token_info = payload.get("token_info")
    has_draft_rejected_only = status_flags.get("has_draft_rejected_only", False)
    has_draft_cancelled_only = status_flags.get("has_draft_cancelled_only", False)
    has_created_by_external_entity = status_flags.get("has_created_by_external_entity", False) 
    has_created_by_entity = status_flags.get("has_created_by_entity", False)

    # Service center transactions don't require token validation
    if transaction_channel in ("service_center", "smart_service_center"):  #update smart_service_center
        return {
            "token_existence": None,
            "channel_match": None,
            "subservice_match": None,
            "token_uniqueness": None,
        }

    # Existing exemptions: below cases should not have have token
    exempt = (
        has_draft_cancelled_only
        or has_draft_rejected_only
        or has_created_by_external_entity
        or transaction_subservice in SERVICE_SHOULD_NOT_HAVE_TOKEN
        or ( has_created_by_entity and transaction_subservice in SERVICE_SHOULD_NOT_HAVE_TOKEN_IF_CREATED_BY_ENTITY )
    )

  # update token check to check existance on application stage type
    application_tokens = [
        token for token in (token_info or [])
        if token.get("token_stage_type") == "application"
    ]

    token_existence = (
        not bool(application_tokens)
        if exempt
        else bool(application_tokens)
    )
    
    # Exempt transactions: skip remaining validations
    if exempt:
        return {
            "token_existence": token_existence,
            "channel_match": None,
            "subservice_match": None,
            "token_uniqueness": None,
        }
    # Non-exempt transactions without application token
    if not application_tokens:
        return {
            "token_existence": False,
            "channel_match": None,
            "subservice_match": None,
            "token_uniqueness": None,
        }



    # Update Case No token provided for application stage 
    if not token_existence:
        return {
            "token_existence": token_existence,
            "channel_match": None,
            "subservice_match": None,
            "token_uniqueness": None,
        }

    # Case 2: Token provided - perform all checks
    # token_existence = True
    channel_match = False
    subservice_match = False
    token_uniqueness = True  # Assume unique unless proven otherwise

    # Group tokens by channel to check for duplicates #update by adding stage_level
    channel_token_count = defaultdict(lambda: defaultdict(set)) # update to support two grouping level

    for token in token_info:
        token_stage_type = token.get("token_stage_type")
        channel = token.get("token_channel_id")
        token_id = token.get("token")

        if not channel or not token_id or not token_stage_type:
            continue

        channel_token_count[token_stage_type][channel].add(token_id)

    # Check if any stage and channel has more than one unique token
    if any(
        len(tokens) > 1 
        for channels in channel_token_count.values()
        for tokens in channels.values()
        ):
        token_uniqueness = False

    # Check if any token matches transaction channel and subservice
    for token in token_info:
        if token.get("token_channel_id") == transaction_channel:
            channel_match = True

        if token.get("token_subservice") == transaction_subservice:
            subservice_match = True

    return {
        "token_existence": token_existence,
        "channel_match": channel_match,
        "subservice_match": subservice_match,
        "token_uniqueness": token_uniqueness,
    }
