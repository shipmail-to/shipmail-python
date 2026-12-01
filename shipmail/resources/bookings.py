from __future__ import annotations

from typing import TYPE_CHECKING

from .._base_client import RequestOptions
from .._pagination import AsyncPage, SyncPage

if TYPE_CHECKING:
    from .._client import AsyncShipmail, Shipmail
    from .._types.booking import Booking, BookingList, ListBookingsParams
    from .._types.common import MethodOptions


def _query(params: ListBookingsParams | None) -> dict[str, str | int | bool | list[str] | None]:
    if params is None:
        return {}
    return {
        "booking_page_id": params.get("booking_page_id"),
        "status": params.get("status"),
        "from": params.get("from_"),
        "to": params.get("to"),
        "cursor": params.get("cursor"),
        "limit": params.get("limit"),
    }


class SyncBookings:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def list(self, params: ListBookingsParams | None = None, options: MethodOptions | None = None) -> BookingList:
        return self._client.request(RequestOptions(
            method="GET", path="/bookings", query=_query(params), method_options=options,
        ))

    def list_auto_paginating(self, params: ListBookingsParams | None = None) -> SyncPage[Booking]:
        return SyncPage(self._client, "/bookings", _query(params))


class AsyncBookings:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def list(self, params: ListBookingsParams | None = None, options: MethodOptions | None = None) -> BookingList:
        return await self._client.request(RequestOptions(
            method="GET", path="/bookings", query=_query(params), method_options=options,
        ))

    def list_auto_paginating(self, params: ListBookingsParams | None = None) -> AsyncPage[Booking]:
        return AsyncPage(self._client, "/bookings", _query(params))
