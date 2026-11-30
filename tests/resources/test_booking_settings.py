import json

import httpx

from tests.conftest import json_response, make_async_client, make_client

VALUES = {
    "accent": "ink",
    "corners": "round",
    "show_badge": False,
    "embed_allowed_sites": [],
}
SETTINGS = {
    "object": "booking_settings",
    "entitled": True,
    "saved": VALUES,
    "effective": VALUES,
}


def handler(request: httpx.Request) -> httpx.Response:
    assert request.url.path == "/v1/booking-settings"
    if request.method == "PATCH":
        assert json.loads(request.content) == {"show_badge": False}
    else:
        assert request.method == "GET"
        assert request.content == b""
    return json_response(SETTINGS)


def test_booking_settings() -> None:
    with make_client(handler) as client:
        assert client.booking_settings.get() == SETTINGS
        assert client.booking_settings.update({"show_badge": False}) == SETTINGS


async def test_async_booking_settings() -> None:
    async with make_async_client(handler) as client:
        assert await client.booking_settings.get() == SETTINGS
        assert await client.booking_settings.update({"show_badge": False}) == SETTINGS
