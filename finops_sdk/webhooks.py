"""Webhook signature verification helpers for FinOps."""

import hashlib
import hmac
import json
import time

from finops_sdk.exceptions import FinOpsSignatureError


def verify_webhook_signature(
    payload: bytes | str,
    signature_header: str,
    secret: str,
    tolerance_seconds: int = 300,
) -> bool:
    """Verify a FinOps-Signature header (`t=<ts>,v1=<hex>`).

    Args:
        payload: Raw request body bytes (or UTF-8 string).
        signature_header: Value of the `FinOps-Signature` HTTP header.
        secret: Merchant or endpoint webhook secret (`whsec_...`).
        tolerance_seconds: Max allowed age of the timestamp (default 5 minutes).
    """
    if not signature_header or not secret:
        return False

    raw_bytes = payload.encode("utf-8") if isinstance(payload, str) else payload

    try:
        parts = dict(item.strip().split("=", 1) for item in signature_header.split(","))
        timestamp = int(parts["t"])
        expected_sig = parts["v1"]
    except (KeyError, ValueError):
        return False

    if abs(time.time() - timestamp) > tolerance_seconds:
        return False

    signed_payload = f"{timestamp}.".encode("utf-8") + raw_bytes
    computed = hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(computed, expected_sig)


def construct_event(
    payload: bytes | str,
    signature_header: str,
    secret: str,
    tolerance_seconds: int = 300,
) -> dict:
    """Verify the webhook signature and parse the JSON event payload.

    Raises:
        FinOpsSignatureError: If the signature is missing, expired, or invalid,
            or if the payload is not valid JSON.
    """
    if not verify_webhook_signature(payload, signature_header, secret, tolerance_seconds):
        raise FinOpsSignatureError("Invalid or expired FinOps webhook signature")

    raw_str = payload.decode("utf-8") if isinstance(payload, bytes) else payload
    try:
        return json.loads(raw_str)
    except json.JSONDecodeError as exc:
        raise FinOpsSignatureError(f"Invalid webhook JSON payload: {exc}") from exc
