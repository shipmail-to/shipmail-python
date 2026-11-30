from typing import Literal, TypedDict

BookingCornerStyle = Literal["round", "soft", "square"]


class BookingSettingsValues(TypedDict):
    accent: str
    corners: BookingCornerStyle
    show_badge: bool
    embed_allowed_sites: list[str]


class BookingSettings(TypedDict):
    """saved is what the organization stored; effective is what its booking pages apply."""

    object: Literal["booking_settings"]
    entitled: bool
    saved: BookingSettingsValues
    effective: BookingSettingsValues


class UpdateBookingSettingsParams(TypedDict, total=False):
    accent: str
    corners: BookingCornerStyle
    show_badge: bool
    embed_allowed_sites: list[str]
