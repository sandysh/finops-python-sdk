# FinOps Python SDK (`finops-sdk`)

Official Python client for the **FinOps Nepal Payment Gateway** (`eSewa`, `Khalti`, `Fonepay`, `ConnectIPS`).

## Installation

```bash
pip install -e ./sdk
```

## Quickstart

```python
from finops_sdk import FinOpsClient

client = FinOpsClient(
    api_key="fo_test_...",  # or fo_live_... for production
    base_url="http://localhost:8000",
)

# 1. Create a customer
customer = client.customers.create(name="Aarav Shrestha", email="aarav@example.com")

# 2. Start a one-time checkout session (amounts are in paisa: 50000 = NPR 500.00)
session = client.checkout_sessions.create(
    amount=50000,
    product_name="Artisan Coffee Box",
    customer_id=customer["id"],
)
# Redirect the customer's browser to: session["payment_link"]
```

## Webhook Verification

```python
from finops_sdk import construct_event, FinOpsSignatureError

try:
    event = construct_event(
        payload=request_body_bytes,
        signature_header=request.headers["FinOps-Signature"],
        secret="whsec_...",
    )
except FinOpsSignatureError:
    return 400
```
