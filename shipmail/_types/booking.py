from __future__ import annotations

from typing import Literal, TypedDict

from .common import Pagination, PaginationParams

BookingStatus = Literal["confirmed", "cancelled"]


class BookingAnswer(TypedDict):
    question_id: str
    label: str
    value: str


class BookingBooker(TypedDict):
    name: str
    address: str


class Booking(TypedDict):
    id: str
    booking_page_id: str
    mailbox_address: str
    status: BookingStatus
    starts_at: str
    ends_at: str
    booker: BookingBooker
    booker_time_zone: str | None
    metadata: dict[str, str]
    answers: list[BookingAnswer] | None
    created_at: str
    updated_at: str


class BookingList(TypedDict):
    data: list[Booking]
    pagination: Pagination


class ListBookingsParams(PaginationParams, total=False):
    booking_page_id: str
    status: BookingStatus
    from_: str
    to: str
