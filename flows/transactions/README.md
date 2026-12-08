# Transaction Data Quality Validation

A Python module for validating transaction data quality. This is a standalone implementation that validates transaction history and computes a comprehensive quality score.

## Quick Start

### Installation

Install dependencies:

```bash
pip install -r requirements.txt
```

### Basic Usage

```python
from tasks.data.flows.transactions import validate_transaction

# Your transaction data
transaction_data = {
    "transaction_data": "TXN-12345",
    "entity_id": "ENT-001",
    "transaction_channel_id": "mobile",
    "service_info": {
        "service_id": "SRV-123",
        "completion_time": 300,
        "is_automated_cp": "false",
        "has_fees_cp": "true"
    },
    "token_info": [...],
    "status_info": [...]
}

# Validate
result = validate_transaction(transaction_data)

# Check results
if result["status"] == "success":
    print(f"Transaction: {result['transaction_data']}")
    print(f"Total time: {result['computations']['total_time']} seconds")
    print(f"Quality checks: {result['quality']}")
else:
    print(f"Error: {result['error']}")
```

### Running Examples

```bash
cd tasks/data/flows/transactions
python example.py
```

### Running Tests

```bash
cd tasks/data/flows/transactions
pytest test_transactions.py -v
```

## Features

- ✅ **Schema Validation** - Validates transaction data against a JSON schema
- ✅ **Comprehensive Checks** - Status order, duplicates, fees, tokens, service rules
- ✅ **Time Calculations** - Entity time spent, total time, return to customer tracking
- ✅ **Organized Structure** - Modular design with clear separation of concerns
- ✅ **Error Handling** - Graceful error handling with detailed messages
- ✅ **Well Documented** - Complete documentation and examples

## Directory Structure

```
transactions/
├── __init__.py                 # Package exports
├── main.py                     # Main validation orchestration
├── requirements.txt            # Dependencies
├── example.py                  # Usage examples
├── test_transactions.py        # Test suite
├── validators/                 # Core validators
│   ├── __init__.py
│   ├── schema_validator.py    # JSON schema validation
│   ├── input_processor.py     # Input data processing
│   ├── status_order.py        # Status transition validation
│   ├── distinct_status.py     # Duplicate status detection
│   ├── distinct_fee.py        # Fee uniqueness validation
│   └── token_validator.py     # Token validation
└── service_validators/        # Service-specific validators
    ├── __init__.py
    ├── computations.py        # Metric calculations
    └── service_validator.py   # Business rule validation
```

## Input/Output Formats

### Expected Input Format

````python
{
    "transaction_data": str,                    # Transaction ID
    "entity_id": str,                          # Entity ID
    "transaction_channel_id": str,             # "mobile"|"online_services"|"service_center"|"smart_service_center"
    "entity_time_spent": float | None,         # Optional: entity time in seconds
    "service_info": {                          # Optional (required for non-service_center)
        "service_id": str,
        "completion_time": float,
        "is_automated_cp": "true"|"false"|"partial",
        "has_fees_cp": "true"|"false"|"partial"
    },
    "token_info": [                           # Optional
        {
            "token": str,
            "token_channel_id": str,
            "token_subservice": str
        }
    ],
Validates that status transitions follow allowed patterns. For example, `submitted` can only transition to `inprogress_by_customer`, `inprogress_by_entity`, `closed_approved`, `closed_rejected`, or `cancelled_by_customer`.

### Distinct Status
Checks that critical statuses (like `closed_approved`, `submitted`, etc.) don't repeat sequentially. Some exceptions exist for specific services.

### Distinct Fee
Validates that all positive fee values in the transaction history are unique (no duplicates).

### Token Validation
- Checks token existence
- Validates channel match between token and transaction
- Validates subservice match
- Ensures token uniqueness per channel

### Service Validation
Business rules based on service configuration:
- **Fee validation**: Checks if fees match service configuration
- **Employee validation**: Verifies employee involvement matches automation level
- **Submit validation**: Ensures proper submission flow
- **Entity intervention**: Validates entity involvement based on automation
- **Time validation**: Checks if entity time aligns with automation level

## Channel-Specific Behavior

### Mobile / Online Services
- Full validation suite
- Token validation required
- Service info required

### Service Center / Smart Service Center
- Simplified validation
- Token validation skipped (returns None)
- Service info optional
- Some status checks skipped

## Dependencies

- `jsonschema_rs`: For fast JSON schema validation

## Output Format

```python
{
    "transaction_data": str,
    "status": "success" | "error",
    "error": str | None,                      # Only present if schema validation fails
    "computations": {
        "has_returned_to_customer": bool,
        "reopened": bool,
        "entity_time_spent": float,           # Seconds
        "total_time": float,                  # Seconds
        "inprogress_by_customer_count": int,
        "total_calculated_status_count": int
    },
    "quality": {
        "distinct_status": bool | None,
        "distinct_fee": bool | None,
        "status_order": bool | None,
        "service_info_provided": bool | None,
        "fee_validation": bool | None,
        "employee_validation": bool | None,
        "submit_validation": bool | None,
        "entity_intervention_validation": bool | None,
        "entity_time_validation": bool | None,
        "token_existence": bool | None,
        "token_uniqueness": bool | None,
        "channel_match": bool | None,
        "subservice_match": bool | None
    }
}
````

## Validation Rules

### Status Order Validation

Validates that status transitions follow allowed patterns. For example, `submitted` can only transition to `inprogress_by_customer`, `inprogress_by_entity`, `closed_approved`, `closed_rejected`, or `cancelled_by_customer`.

### Distinct Status

Checks that critical statuses (like `closed_approved`, `submitted`, etc.) don't repeat sequentially. Some exceptions exist for specific services.

### Distinct Fee

Validates that all positive fee values in the transaction history are unique (no duplicates).

### Token Validation

- Checks token existence
- Validates channel match between token and transaction
- Validates subservice match
- Ensures token uniqueness per channel

### Service Validation

Business rules based on service configuration:

- **Fee validation**: Checks if fees match service configuration
- **Employee validation**: Verifies employee involvement matches automation level
- **Submit validation**: Ensures proper submission flow
- **Entity intervention**: Validates entity involvement based on automation
- **Time validation**: Checks if entity time aligns with automation level

## Error Handling

- Schema validation errors return a structured error response with details
- All other exceptions are raised and not caught, allowing the caller to handle them
- Each validation module may raise exceptions that will propagate to the caller

## Logging

The module uses Python's built-in `logging` module. Configure it in your application:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```
