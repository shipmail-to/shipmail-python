from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import quote

from .._base_client import RequestOptions
from .._pagination import AsyncPage, SyncPage, _pagination_query

if TYPE_CHECKING:
    from .._client import AsyncShipmail, Shipmail
    from .._types.booking_page import (
        BookingPage,
        BookingPageSlots,
        CreateBookingPageParams,
        DuplicateBookingPageParams,
        GetBookingPageSlotsParams,
        ListBookingPagesParams,
        UpdateBookingPageParams,
    )
    from .._types.common import MethodOptions, PaginatedResponse


def _page(page_id: str) -> str:
    return f"/booking-pages/{quote(page_id, safe='')}"


def _slots_query(
    params: GetBookingPageSlotsParams | None,
) -> dict[str, str | int | bool | None]:
    return {
        "from": params.get("from") if params else None,
        "to": params.get("to") if params else None,
        "duration": params.get("duration") if params else None,
    }


class SyncBookingPages:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def create(
        self, params: CreateBookingPageParams, options: MethodOptions | None = None
    ) -> BookingPage:
        return self._client.request(
            RequestOptions(method="POST", path="/booking-pages", body=params, method_options=options)
        )

    def list(
        self, params: ListBookingPagesParams | None = None, options: MethodOptions | None = None
    ) -> PaginatedResponse:
        return self._client.request(
            RequestOptions(
                method="GET",
                path="/booking-pages",
                query=_pagination_query(params),
                method_options=options,
            )
        )

    def list_auto_paginating(self, *, limit: int | None = None) -> SyncPage[BookingPage]:
        return SyncPage(self._client, "/booking-pages", {"limit": limit})

    def get(self, id: str, options: MethodOptions | None = None) -> BookingPage:
        return self._client.request(
            RequestOptions(method="GET", path=_page(id), method_options=options)
        )

    def slots(
        self,
        id: str,
        params: GetBookingPageSlotsParams | None = None,
        options: MethodOptions | None = None,
    ) -> BookingPageSlots:
        return self._client.request(
            RequestOptions(
                method="GET",
                path=f"{_page(id)}/slots",
                query=_slots_query(params),
                method_options=options,
            )
        )

    def duplicate(
        self,
        id: str,
        params: DuplicateBookingPageParams | None = None,
        options: MethodOptions | None = None,
    ) -> BookingPage:
        """Copy settings into a paused page on the same mailbox."""
        return self._client.request(
            RequestOptions(
                method="POST", path=f"{_page(id)}/duplicate", body=params or {}, method_options=options
            )
        )

    def update(
        self, id: str, params: UpdateBookingPageParams, options: MethodOptions | None = None
    ) -> BookingPage:
        return self._client.request(
            RequestOptions(method="PATCH", path=_page(id), body=params, method_options=options)
        )

    def delete(self, id: str, options: MethodOptions | None = None) -> None:
        self._client.request(RequestOptions(method="DELETE", path=_page(id), method_options=options))


class AsyncBookingPages:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def create(
        self, params: CreateBookingPageParams, options: MethodOptions | None = None
    ) -> BookingPage:
        return await self._client.request(
            RequestOptions(method="POST", path="/booking-pages", body=params, method_options=options)
        )

    async def list(
        self, params: ListBookingPagesParams | None = None, options: MethodOptions | None = None
    ) -> PaginatedResponse:
        return await self._client.request(
            RequestOptions(
                method="GET",
                path="/booking-pages",
                query=_pagination_query(params),
                method_options=options,
            )
        )

    def list_auto_paginating(self, *, limit: int | None = None) -> AsyncPage[BookingPage]:
        return AsyncPage(self._client, "/booking-pages", {"limit": limit})

    async def get(self, id: str, options: MethodOptions | None = None) -> BookingPage:
        return await self._client.request(
            RequestOptions(method="GET", path=_page(id), method_options=options)
        )

    async def slots(
        self,
        id: str,
        params: GetBookingPageSlotsParams | None = None,
        options: MethodOptions | None = None,
    ) -> BookingPageSlots:
        return await self._client.request(
            RequestOptions(
                method="GET",
                path=f"{_page(id)}/slots",
                query=_slots_query(params),
                method_options=options,
            )
        )

    async def duplicate(
        self,
        id: str,
        params: DuplicateBookingPageParams | None = None,
        options: MethodOptions | None = None,
    ) -> BookingPage:
        """Copy settings into a paused page on the same mailbox."""
        return await self._client.request(
            RequestOptions(
                method="POST", path=f"{_page(id)}/duplicate", body=params or {}, method_options=options
            )
        )

    async def update(
        self, id: str, params: UpdateBookingPageParams, options: MethodOptions | None = None
    ) -> BookingPage:
        return await self._client.request(
            RequestOptions(method="PATCH", path=_page(id), body=params, method_options=options)
        )

    async def delete(self, id: str, options: MethodOptions | None = None) -> None:
        await self._client.request(
            RequestOptions(method="DELETE", path=_page(id), method_options=options)
        )
