from __future__ import annotations

from typing import TYPE_CHECKING

from .._base_client import RequestOptions
from .._types.booking_settings import BookingSettings, UpdateBookingSettingsParams
from .._types.common import MethodOptions

if TYPE_CHECKING:
    from .._client import AsyncShipmail, Shipmail



class SyncBookingSettings:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def get(self, options: MethodOptions | None = None) -> BookingSettings:
        return self._client.request(
            RequestOptions(method="GET", path="/booking-settings", method_options=options)
        )

    def update(
        self, params: UpdateBookingSettingsParams, options: MethodOptions | None = None
    ) -> BookingSettings:
        return self._client.request(
            RequestOptions(
                method="PATCH", path="/booking-settings", body=params, method_options=options
            )
        )



class AsyncBookingSettings:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def get(self, options: MethodOptions | None = None) -> BookingSettings:
        return await self._client.request(
            RequestOptions(method="GET", path="/booking-settings", method_options=options)
        )

    async def update(
        self, params: UpdateBookingSettingsParams, options: MethodOptions | None = None
    ) -> BookingSettings:
        return await self._client.request(
            RequestOptions(
                method="PATCH", path="/booking-settings", body=params, method_options=options
            )
        )
