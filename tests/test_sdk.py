"""Unit tests for finops-sdk."""

import hashlib
import hmac
import json
import time

import httpx
import pytest

from finops_sdk import (
    FinOpsAPIError,
    FinOpsClient,
    FinOpsSignatureError,
    construct_event,
    verify_webhook_signature,
)


def _sign(payload: bytes, secret: str, ts: int | None = None) -> str:
    timestamp = ts if ts is not None else int(time.time())
    msg = f"{timestamp}.".encode() + payload
    sig = hmac.new(secret.encode(), msg, hashlib.sha256).hexdigest()
    return f"t={timestamp},v1={sig}"


def test_client_resources_and_auth_header():
    seen_requests = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_requests.append(request)
        if request.url.path == "/v1/customers" and request.method == "POST":
            return httpx.Response(201, json={"id": "cust_1", "name": "Sita"})
        if request.url.path == "/v1/checkout_sessions" and request.method == "POST":
            return httpx.Response(201, json={"id": "inv_1", "payment_link": "http://localhost:8000/p/tok"})
        return httpx.Response(404, json={"detail": "Not found"})

    mock_http = httpx.Client(transport=httpx.MockTransport(handler))
    with FinOpsClient(api_key="fo_test_abc", base_url="http://localhost:8000", http_client=mock_http) as client:
        cust = client.customers.create(name="Sita", email="sita@example.com")
        assert cust["id"] == "cust_1"

        session = client.checkout_sessions.create(amount=99900, product_name="Pro Plan", customer_id=cust["id"])
        assert session["payment_link"].endswith("/p/tok")

        with pytest.raises(FinOpsAPIError) as exc_info:
            client.customers.get("missing")
        assert exc_info.value.status_code == 404

    assert all(r.headers["Authorization"] == "Bearer fo_test_abc" for r in seen_requests)


def test_webhook_signature_and_construct_event():
    secret = "whsec_test_secret"
    payload = json.dumps({"type": "invoice.paid", "data": {"object": {"id": "inv_1"}}}).encode()
    sig = _sign(payload, secret)

    assert verify_webhook_signature(payload, sig, secret) is True
    event = construct_event(payload, sig, secret)
    assert event["type"] == "invoice.paid"

    assert verify_webhook_signature(payload, sig, "wrong_secret") is False
    expired_sig = _sign(payload, secret, ts=int(time.time()) - 1000)
    with pytest.raises(FinOpsSignatureError):
        construct_event(payload, expired_sig, secret)
