"""Exceptions raised by the FinOps Python SDK."""


class FinOpsError(Exception):
    """Base exception for all FinOps SDK errors."""

    def __init__(self, message: str, status_code: int | None = None, detail: object = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.detail = detail


class FinOpsAPIError(FinOpsError):
    """Raised when the FinOps API returns a 4xx or 5xx response."""


class FinOpsSignatureError(FinOpsError):
    """Raised when webhook signature verification fails."""
