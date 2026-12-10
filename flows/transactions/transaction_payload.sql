-- transaction_json_payload
-- Returns one JSONB transaction_payload, ready to pass to validate_transaction.  transaction_json_payload  transaction_json_payload
WITH input AS (
  SELECT
    '0199a3c6-7741-44b2-b04d-7b6159e48472'::uuid AS transaction_id
)
SELECT json_build_object(
  'transaction_data', datalake_transactiondata.id,
  'entity_time_spent', COALESCE(EXTRACT(EPOCH FROM datalake_transactiondata.entity_time_spent)::double precision::text, 'None'),
  'transaction_channel_id', datalake_transactiondata.channel_id,
  'entity_id', datalake_transactiondata.entity_id,
  'token_info', tokens.token_info,


 'service_info', CASE
	WHEN khadamati_subservice.id IS NULL THEN '{}'::json
    ELSE json_build_object(
    'service_id', khadamati_subservice.id,
    'has_fees_cp', khadamati_subservice.has_fees_cp,
    'khadamati_has_fees', khadamati_subservice."hasFees"::TEXT,
    'is_automated_cp', khadamati_subservice.is_automated_cp,
    'khadamati_is_automated', khadamati_subservice.is_immediate::TEXT,
    'completion_time', COALESCE(EXTRACT(EPOCH FROM khadamati_subservice.completion_time)::double precision::text, 'None'),
    -- TODO: Source this configuration from khadamati_subservice when available.
    'service_target_config', json_build_object(
      'default', json_build_object(
        'end_status', jsonb_build_array('closed_approved', 'closed_rejected', 'cancelled_by_customer'),
        'start_status', jsonb_build_array('submitted'),
        'completion_time', COALESCE(EXTRACT(EPOCH FROM khadamati_subservice.completion_time)::double precision::text, 'None'),
	    'included_public_holidays', jsonb_build_array('2026-12-02', '2026-12-03'),
    	'starting_hours', '04:00:00+00',
    	'ending_hours', '12:00:00+00',	
        'include_weekends', 'true'::text
      )
    )
  )
  END,
  'status_info', statuses.status_info
) AS transaction_payload
FROM input
JOIN public.datalake_transactiondata ON datalake_transactiondata.id = input.transaction_id
LEFT JOIN public.khadamati_subservice ON datalake_transactiondata.sub_service_id = khadamati_subservice.id
-- Aggregate tokens separately so multiple tokens do not duplicate statuses.
CROSS JOIN LATERAL (
  SELECT COALESCE(
    json_agg(
      json_build_object(
        'token', datalake_usertokendata.token_name,
		        'token_created_at', to_char(
          datalake_usertokendata."time" AT TIME ZONE 'UTC',
          'YYYY-MM-DD"T"HH24:MI:SS.US"+00:00"'
        ), 
        'token_channel_id', datalake_usertokendata.channel_id,
        'token_stage_type', datalake_usertokendata.stage_type,
		'token_subservice', datalake_usertokendata.sub_service_id,

      )
      ORDER BY datalake_usertokendata."time", datalake_usertokendata.token_name, datalake_usertokendata.channel_id, datalake_usertokendata.sub_service_id, datalake_usertokendata.stage_type
    ),
    '[]'::json
  ) AS token_info
  FROM public.datalake_usertokendata
  WHERE datalake_usertokendata.transaction_data = datalake_transactiondata.id
) AS tokens
CROSS JOIN LATERAL (
    SELECT json_agg(
        json_build_object(
            'status_id', datalake_transactionstatuschangedata.id::text,
            'received_at', COALESCE(
                to_char(datalake_transactionstatuschangedata.received_at AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS.MSOF'),
                'None'
                ),
            'entity_time', COALESCE(
                to_char(datalake_transactionstatuschangedata.entity_time AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SSOF'),
                'None'
                ),
            'status_name', COALESCE(datalake_transactionstatuschangedata.status, 'None'),
            'entity_internal_status', COALESCE(datalake_transactionstatuschangedata.entity_internal_status, 'None'),
            'employee_id', COALESCE(datalake_transactionstatuschangedata.employee_id::text, 'None'),
            'employee_name', COALESCE(datalake_transactionstatuschangedata.employee_name::text, 'None'),
            'fees_aed', datalake_transactionstatuschangedata.fees_aed::double precision
            )
            ORDER BY datalake_transactionstatuschangedata.entity_time, datalake_transactionstatuschangedata.received_at, datalake_transactionstatuschangedata.id
            ) AS status_info
    FROM public.datalake_transactionstatuschangedata
    WHERE datalake_transactionstatuschangedata.transaction_data = datalake_transactiondata.id
    AND datalake_transactionstatuschangedata.answer_status = 1
    ) AS statuses
-- Preserve the original query's requirement for at least one accepted status.
WHERE statuses.status_info IS NOT NULL;