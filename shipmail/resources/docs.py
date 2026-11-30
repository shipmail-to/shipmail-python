from __future__ import annotations

from typing import TYPE_CHECKING

from .._base_client import RequestOptions

if TYPE_CHECKING:
    from .._client import AsyncShipmail, Shipmail
    from .._types.common import MethodOptions
    from .._types.docs import DocsSearchResponse


def _search_request(q: str, limit: int | None, options: MethodOptions | None) -> RequestOptions:
    return RequestOptions(method="GET", path="/docs/search", query={"q": q, "limit": limit}, method_options=options)


class SyncDocs:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def search(self, *, q: str, limit: int | None = None, options: MethodOptions | None = None) -> DocsSearchResponse:
        return self._client.request(_search_request(q, limit, options))


class AsyncDocs:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def search(
        self, *, q: str, limit: int | None = None, options: MethodOptions | None = None
    ) -> DocsSearchResponse:
        return await self._client.request(_search_request(q, limit, options))
