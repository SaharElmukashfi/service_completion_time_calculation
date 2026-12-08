import pytest

from ..test_transactions_validators.transaction_data import (
    override_service_info,
    override_status_flags,
    override_token_info,
    payload_override,
)
from ..validators.token_validator import validate_token


@pytest.mark.parametrize(
        "service_info_override, channel_id, flags_override,token_override, " \
        "token_existance_expected, channel_match_expected, subservice_match_expected, token_uniqueness_expected",
        [
            (override_service_info(service_id="40a65136-0335-0000-0000-1e36ce774f63"), 
             "service_center",override_status_flags(has_submitted=True),
             override_token_info([{"token_channel_id": "service_center"}]), None, None, None, None), 
             # token_transaction_service_center

            (override_service_info(service_id="40a65136-0335-0000-0000-1e36ce774f63"),
             "service_center",override_status_flags(has_submitted=True),
             {}, None, None, None, None), 
             # no_token_transaction_service_center

            ({},
             "mobile",override_status_flags(has_submitted=True),
             override_token_info([{"token_channel_id": "mobile","token_stage_type": "application"}, {"token_channel_id": "service_center"},
                                  {"token_channel_id": "online_services"}]),
               True, True, False, True), 
             # token_no_service_info

            ({},
             "mobile",override_status_flags(has_submitted=True),
              {}, 
              False, None, None, None), 
             # no_token_no_service_info

            (override_service_info(service_id="40a65136-0335-0000-0000-1e36ce774f63"),
             "mobile",override_status_flags(has_created_by_external_entity=True),
              [],
              True, None, None, None),  
             # no_token_created_by_external_entity
            
            (override_service_info(service_id="40a65136-0335-0000-0000-1e36ce774f63"),
             "mobile",override_status_flags(has_created_by_external_entity=True),
             override_token_info([{"token_channel_id": "online_services", "token_stage_type": "application"},{"token_channel_id": "service_center"},{"token_channel_id": "online_services"}]), 
             False, None, None, None), 
             # token_created_by_external_entity
            
            (override_service_info(service_id="40a65136-0335-0000-0000-1e36ce774f63"), 
             "mobile",override_status_flags(has_submitted=True),
             override_token_info([{"token_channel_id": "mobile", "token_stage_type": "application"},
                                  {"token_channel_id": "service_center", "token_stage_type": "application"},
                                  {"token_channel_id": "online_services"}]), 
             True, True, True, True),
               # each_token_different_channel

            (override_service_info(service_id="0199bdb0-340a-4483-aa2e-60262a124581"), 
             "mobile",override_status_flags(has_submitted=True),
             override_token_info([{"token_channel_id": "mobile","token_stage_type": "application"}, 
                                  {"token_channel_id": "online_services", "token_stage_type": "application"},
                                  {"token_channel_id": "online_services", "token_stage_type": "application"}]), 
             True, True, False, False),
               # token_dublicate_channel_missmatch_servie

            (override_service_info(service_id="e6b30fe0-b634-49c0-af88-5f604c09b4ec"),
             "mobile",override_status_flags(has_submitted=True),
             override_token_info([{"token_channel_id": "online_services",  "token_stage_type": "application"},{"token_channel_id": "service_center"},{"token_channel_id": "online_services"}]), 
             False, None, None, None), 
             # token_created_with_service_that_should_not_have_token

             (override_service_info(service_id="e6b30fe0-b634-49c0-af88-5f604c09b4ec"),
             "mobile",override_status_flags(has_submitted=True),
             {}, 
             True, None, None, None), 
             # no_token_with_service_that_should_not_have_token

            (override_service_info(service_id="8636f6d3-ceda-45b1-bd94-a87936ee09ca"),
             "mobile",override_status_flags(has_created_by_entity=True),
             override_token_info([{"token_channel_id": "online_services",  "token_stage_type": "application"},{"token_channel_id": "service_center"},{"token_channel_id": "online_services"}]), 
             False, None, None, None), 
             # token_created_with_with_service_created_by_entity

             (override_service_info(service_id="8636f6d3-ceda-45b1-bd94-a87936ee09ca"),
             "mobile",override_status_flags(has_created_by_entity=True),
             [], 
             True, None, None, None), 
             # no_token_with_service_created_by_entity
  
          ],

    ids = [
        "token_transaction_service_center",
        "no_token_transaction_service_center",
        "token_no_service_info",
        "no_token_no_service_info",
        "no_token_created_by_external_entity",
        "token_created_by_external_entity",
        "each_token_different_channel",
        "token_dublicate_channel_missmatch_servie",
        "token_created_with_service_that_should_not_have_token_list",
        "no_token_with_service_that_should_not_have_token",
        "token_created_with_with_service_created_by_entity",
        "no_token_with_service_created_by_entity",
                    ],
)

def test_token_validation(service_info_override, channel_id, flags_override, token_override, 
                          token_existance_expected, channel_match_expected, subservice_match_expected, token_uniqueness_expected):
    payload = payload_override(service_info=service_info_override, 
                               transaction_channel_id= channel_id, 
                               token_info=token_override)
    result = validate_token(payload,status_flags=flags_override)
    assert result["token_existence"] ==  token_existance_expected
    assert result["channel_match"] == channel_match_expected
    assert result["subservice_match"] == subservice_match_expected
    assert result["token_uniqueness"] == token_uniqueness_expected