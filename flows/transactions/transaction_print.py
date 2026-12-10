from datetime import timedelta

# python -m flows.transactions.transaction_print
from flows.transactions.main import validate_transaction
from flows.transactions.transaction_payload import updated_transaction_payload

# from flows.transactions.validators.service_validator import validate_service_related
# from flows.transactions.validators.input_processor import process_input

# Run validation first
print_transaction_result = validate_transaction(updated_transaction_payload)
print("transaction_id: ", print_transaction_result['transaction_data'])

# print("result: ", print_transaction_result )

# computations
print(print_transaction_result['computations'])

# print(print_transaction_result['computations']['entity_time_spent'])
# print("entity_time_spent:", timedelta(seconds=print_transaction_result['computations']['entity_time_spent']))

# payload_info --------------------------------------------------------------------------------------------------------------------
# print(updated_transaction_payload)

# print("token: ",updated_transaction_payload['token_info'])

# print("transaction service:", repr(updated_transaction_payload["service_info"].get("service_id")))
# print("token service: ", repr(updated_transaction_payload["token_info"][0].get("token_subservice")))

# # print("transaction_id: ", print_transaction_result['transaction_data'])
# print("\nsubservice_match:", print_transaction_result['quality']['subservice_match'] , "\n")


# print("token_existence:", print_transaction_result['quality']['token_existence'])
# print("service_existence:", print_transaction_result['quality']['service_info_provided'], "\n")



# print("Automation flags: ",
#       "\n is_immediate: ", updated_transaction_payload['service_info']['khadamati_is_automated'],
#       "\n is_automated_cp: ", updated_transaction_payload['service_info']['is_automated_cp'],
#       "\n updated_is_automated:", updated_transaction_payload["service_info"].get("updated_is_automated"))

# print("fees_flag: \n",
#     f"khadamati_has_fees: {updated_transaction_payload['service_info']['khadamati_has_fees']},\n "
#     f"has_fees_cp:        {updated_transaction_payload['service_info']['has_fees_cp']},\n "
#     f"updated_has_fees:   {updated_transaction_payload['service_info'].get('updated_has_fees')}"
# )

# Quality results: 
# ----------------
# print(print_transaction_result['quality'])


### Token related validations:
# ----------------------------
# print("tokens related")
# print("token_existence:", print_transaction_result['quality']['token_existence'])
# print("token_uniqueness:", print_transaction_result['quality']['token_uniqueness'])
# print("channel_match:", print_transaction_result['quality']['channel_match'])
# print("subservice_match:", print_transaction_result['quality']['subservice_match'])


#### Entity related validations:
# ------------------------------
# print("employee_validation:", print_transaction_result['quality']['employee_validation'])
# print("entity_time_validation:", print_transaction_result['quality']['entity_time_validation'])
# print("entity_intervention_validation:", print_transaction_result['quality']['entity_intervention_validation'])
# print("entity_time_spent:", print_transaction_result['computations']['entity_time_spent'])


# print("service_info_provided:", print_transaction_result['quality']['service_info_provided'])
# print("submit_validation:", print_transaction_result['quality']['submit_validation'])
# print("status order:", print_transaction_result['quality']['status_order'])
# print("fee_validation:", print_transaction_result['quality']['fee_validation'])
# print("fee_validation:", print_transaction_result['quality']['distinct_fee'])


# --------------------------------------------------------------------------------------------------------------------
# not sure------------------------------------
# process_result = process_input(updated_transaction_payload)
# print(process_result['status_flags'])
# service_validation_result = validate_service_related(updated_transaction_payload, process_result['status_flags'], 
# updated_transaction_payload.get('entity_time_spent', 0))
# pprint.pprint(service_validation_result)
# from flows.transactions.validators.token_validator import validate_token