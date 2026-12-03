"""Small HTTP layer shared by all provider adapters."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from world_trade_mcp.config import settings

logger = logging.getLogger(__name__)


class ProviderError(RuntimeError):
    """Raised when an upstream data provider cannot fulfil a request."""


async def get_json(
    url: str,
    *,
    params: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> Any:
    """GET JSON without exposing credential-bearing URLs in raised errors."""
    timeout = httpx.Timeout(settings.http_timeout_seconds)
    request_headers = {
        "Accept": "application/json",
        "User-Agent": "world-trade-mcp/0.1.0 (+https://github.com/trehsan1-creator/world-trade-mcp)",
    }
    if headers:
        request_headers.update(headers)

    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
            response = await client.get(url, params=params, headers=request_headers)
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                suffix = f" Retry-After: {retry_after}." if retry_after else ""
                raise ProviderError(f"Upstream provider rate limit reached.{suffix}")
            response.raise_for_status()
            try:
                return response.json()
            except ValueError as exc:
                raise ProviderError("Upstream provider returned a non-JSON response.") from exc
    except ProviderError:
        raise
    except httpx.TimeoutException as exc:
        logger.warning("Provider request timed out: %s", url.split("?")[0])
        raise ProviderError("Upstream provider request timed out.") from exc
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        logger.warning("Provider returned HTTP %s: %s", status, url.split("?")[0])
        if status in (401, 403):
            message = "Provider authentication failed or this endpoint is not enabled for the key."
        elif status == 404:
            message = "Provider endpoint or requested dataset was not found."
        elif status >= 500:
            message = "Upstream provider is temporarily unavailable."
        else:
            message = f"Provider rejected the request (HTTP {status}). Check the query parameters."
        raise ProviderError(message) from exc
    except httpx.RequestError as exc:
        logger.warning("Provider connection failed: %s", url.split("?")[0])
        raise ProviderError("Could not connect to the upstream data provider.") from exc
