from __future__ import annotations

import httpx
import pytest

from tests.conftest import json_response, make_async_client, make_client

PAGE = {"data": [], "pagination": {"next_cursor": None, "has_more": False, "limit": 1}}
URL = "https://cdn.example.com/logo.png"


def handle(request: httpx.Request) -> httpx.Response:
    if request.url.path == "/v1/bookings":
        assert request.method == "GET"
        assert dict(request.url.params) == {"status": "confirmed", "from": "2026-12-01T10:00:00Z", "limit": "1"}
        return json_response(PAGE)
    assert request.url.path == "/v1/domains/domain/logo"
    if request.method == "DELETE":
        return httpx.Response(204)
    assert request.method == "PUT"
    assert request.headers["Content-Type"] == "image/png"
    assert request.content == b"png bytes"
    return json_response({"url": URL})


def test_booking_list_and_domain_logo() -> None:
    client = make_client(handle)
    assert client.bookings.list({"status": "confirmed", "from_": "2026-12-01T10:00:00Z", "limit": 1}) == PAGE
    assert client.domains.upload_logo("domain", b"png bytes", "image/png") == {"url": URL}
    assert client.domains.remove_logo("domain") is None


@pytest.mark.asyncio
async def test_async_booking_list_and_domain_logo() -> None:
    client = make_async_client(handle)
    assert await client.bookings.list({"status": "confirmed", "from_": "2026-12-01T10:00:00Z", "limit": 1}) == PAGE
    assert await client.domains.upload_logo("domain", b"png bytes", "image/png") == {"url": URL}
    assert await client.domains.remove_logo("domain") is None
