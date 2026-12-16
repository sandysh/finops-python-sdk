"""Synchronous Python client for the FinOps API."""

from typing import Any

import httpx

from finops_sdk.exceptions import FinOpsAPIError


class _Resource:
    """Base resource helper sharing the parent client's HTTP request method."""

    def __init__(self, client: "FinOpsClient") -> None:
        self._client = client


class CustomersResource(_Resource):
    def create(
        self,
        *,
        name: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload = {k: v for k, v in {"name": name, "email": email, "phone": phone, "metadata": metadata}.items() if v is not None}
        return self._client.request("POST", "/v1/customers", json=payload)

    def list(
        self,
        *,
        email: str | None = None,
        phone: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        params = {k: v for k, v in {"email": email, "phone": phone, "limit": limit, "offset": offset}.items() if v is not None}
        return self._client.request("GET", "/v1/customers", params=params)

    def get(self, customer_id: str) -> dict[str, Any]:
        return self._client.request("GET", f"/v1/customers/{customer_id}")


class ProductsResource(_Resource):
    def create(self, *, name: str, description: str | None = None) -> dict[str, Any]:
        payload = {"name": name}
        if description is not None:
            payload["description"] = description
        return self._client.request("POST", "/v1/products", json=payload)

    def list(self, *, active: bool | None = None, limit: int = 20, offset: int = 0) -> list[dict[str, Any]]:
        params = {k: v for k, v in {"active": active, "limit": limit, "offset": offset}.items() if v is not None}
        return self._client.request("GET", "/v1/products", params=params)

    def get(self, product_id: str) -> dict[str, Any]:
        return self._client.request("GET", f"/v1/products/{product_id}")


class PricesResource(_Resource):
    def create(
        self,
        *,
        product_id: str,
        unit_amount: int,
        currency: str = "NPR",
        interval: str = "month",
        interval_count: int = 1,
        trial_period_days: int | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "product_id": product_id,
            "unit_amount": unit_amount,
            "currency": currency,
            "interval": interval,
            "interval_count": interval_count,
        }
        if trial_period_days is not None:
            payload["trial_period_days"] = trial_period_days
        return self._client.request("POST", "/v1/prices", json=payload)

    def list(
        self,
        *,
        product_id: str | None = None,
        active: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        params = {k: v for k, v in {"product_id": product_id, "active": active, "limit": limit, "offset": offset}.items() if v is not None}
        return self._client.request("GET", "/v1/prices", params=params)


class SubscriptionsResource(_Resource):
    def create(
        self,
        *,
        customer_id: str,
        items: list[dict[str, Any]],
        metadata: dict[str, Any] | None = None,
        success_url: str | None = None,
    ) -> dict[str, Any]:
        """Create a subscription. After the first invoice is paid, the customer is
        redirected to success_url (with invoice_id=<id> appended), if given."""
        payload: dict[str, Any] = {"customer_id": customer_id, "items": items}
        if metadata is not None:
            payload["metadata"] = metadata
        if success_url is not None:
            payload["success_url"] = success_url
        return self._client.request("POST", "/v1/subscriptions", json=payload)

    def list(
        self,
        *,
        customer_id: str | None = None,
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        params = {k: v for k, v in {"customer_id": customer_id, "status": status, "limit": limit, "offset": offset}.items() if v is not None}
        return self._client.request("GET", "/v1/subscriptions", params=params)

    def get(self, subscription_id: str) -> dict[str, Any]:
        return self._client.request("GET", f"/v1/subscriptions/{subscription_id}")

    def cancel(self, subscription_id: str, *, immediately: bool = False) -> dict[str, Any]:
        return self._client.request(
            "POST", f"/v1/subscriptions/{subscription_id}/cancel", params={"immediately": immediately}
        )


class InvoicesResource(_Resource):
    def list(
        self,
        *,
        subscription_id: str | None = None,
        customer_id: str | None = None,
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        params = {
            k: v
            for k, v in {
                "subscription_id": subscription_id,
                "customer_id": customer_id,
                "status": status,
                "limit": limit,
                "offset": offset,
            }.items()
            if v is not None
        }
        return self._client.request("GET", "/v1/invoices", params=params)

    def get(self, invoice_id: str) -> dict[str, Any]:
        return self._client.request("GET", f"/v1/invoices/{invoice_id}")

    def void(self, invoice_id: str) -> dict[str, Any]:
        return self._client.request("POST", f"/v1/invoices/{invoice_id}/void")


class CheckoutSessionsResource(_Resource):
    def create(
        self,
        *,
        amount: int,
        product_name: str,
        currency: str = "NPR",
        customer_id: str | None = None,
        customer_email: str | None = None,
        customer_name: str | None = None,
        description: str | None = None,
        metadata: dict[str, Any] | None = None,
        success_url: str | None = None,
    ) -> dict[str, Any]:
        """Create a one-time checkout session. After a verified payment the customer
        is redirected to success_url (with invoice_id=<id> appended), if given."""
        payload: dict[str, Any] = {
            "amount": amount,
            "product_name": product_name,
            "currency": currency,
        }
        for key, val in {
            "customer_id": customer_id,
            "customer_email": customer_email,
            "customer_name": customer_name,
            "description": description,
            "metadata": metadata,
            "success_url": success_url,
        }.items():
            if val is not None:
                payload[key] = val
        return self._client.request("POST", "/v1/checkout_sessions", json=payload)


class WebhookEndpointsResource(_Resource):
    def create(self, *, url: str, enabled_events: list[str]) -> dict[str, Any]:
        return self._client.request("POST", "/v1/webhook_endpoints", json={"url": url, "enabled_events": enabled_events})

    def list(self) -> list[dict[str, Any]]:
        return self._client.request("GET", "/v1/webhook_endpoints")

    def delete(self, endpoint_id: str) -> None:
        self._client.request("DELETE", f"/v1/webhook_endpoints/{endpoint_id}")


class EventsResource(_Resource):
    def list(self, *, event_type: str | None = None, limit: int = 20, offset: int = 0) -> list[dict[str, Any]]:
        params = {k: v for k, v in {"event_type": event_type, "limit": limit, "offset": offset}.items() if v is not None}
        return self._client.request("GET", "/v1/events", params=params)


class FinOpsClient:
    """Official FinOps API client.

    Use with either `fo_test_...` (Sandbox) or `fo_live_...` (Production) API keys.
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "http://localhost:8000",
        timeout: float = 15.0,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._owns_client = http_client is None
        self._http = http_client or httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers={"Authorization": f"Bearer {api_key}"},
        )

        self.customers = CustomersResource(self)
        self.products = ProductsResource(self)
        self.prices = PricesResource(self)
        self.subscriptions = SubscriptionsResource(self)
        self.invoices = InvoicesResource(self)
        self.checkout_sessions = CheckoutSessionsResource(self)
        self.webhook_endpoints = WebhookEndpointsResource(self)
        self.events = EventsResource(self)

    def __enter__(self) -> "FinOpsClient":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def close(self) -> None:
        if self._owns_client:
            self._http.close()

    def request(self, method: str, path: str, **kwargs: Any) -> Any:
        headers = kwargs.pop("headers", {})
        headers.setdefault("Authorization", f"Bearer {self.api_key}")
        response = self._http.request(method, f"{self.base_url}{path}", headers=headers, **kwargs)
        if response.status_code >= 400:
            try:
                body = response.json()
                detail = body.get("detail", response.text)
            except ValueError:
                detail = response.text
            raise FinOpsAPIError(
                f"FinOps API error [{response.status_code}]: {detail}",
                status_code=response.status_code,
                detail=detail,
            )
        if response.status_code == 204 or not response.content:
            return None
        return response.json()
