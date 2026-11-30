from __future__ import annotations

import httpx

from shipmail import DocsSearchResponse
from tests.conftest import json_response, make_async_client, make_client

RESULTS: DocsSearchResponse = {
    "object": "list",
    "data": [
        {
            "object": "docs_result",
            "title": "Domains",
            "heading": None,
            "url": "https://shipmail.to/docs/api/domains",
            "text": "Manage custom domains.",
        }
    ],
}


def test_search_with_limit() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path == "/v1/docs/search"
        assert dict(request.url.params) == {"q": "DNS & domains", "limit": "3"}
        return json_response(RESULTS)

    with make_client(handler) as client:
        assert client.docs.search(q="DNS & domains", limit=3) == RESULTS


async def test_async_search_without_limit() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert request.url.path == "/v1/docs/search"
        assert dict(request.url.params) == {"q": "DNS & domains"}
        return json_response(RESULTS)

    async with make_async_client(handler) as client:
        assert await client.docs.search(q="DNS & domains") == RESULTS
