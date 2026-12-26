from __future__ import annotations

from typing import Literal, TypedDict

from .common import PaginationParams

ConferencingProviderId = Literal["zoom", "google_meet"]
BookingPageQuestionType = Literal["text", "long_text", "phone"]


class BookingPageQuestion(TypedDict):
    id: str
    label: str
    type: BookingPageQuestionType
    required: bool


class _BookingPageQuestionInputRequired(TypedDict):
    label: str
    type: BookingPageQuestionType


# Leave out "id" for a new question and the server gives it one; keep an existing question's
# "id" to keep it. "required" defaults to False.
class BookingPageQuestionInput(_BookingPageQuestionInputRequired, total=False):
    id: str
    required: bool


# Minutes after midnight in the page's time zone. "end_minutes" is after "start_minutes".
class BookingPageTimeInterval(TypedDict):
    start_minutes: int
    end_minutes: int


# One open interval on a weekday. "day" is 0 (Sunday) to 6 (Saturday). At most 4 per day.
class BookingPageWeeklyInterval(TypedDict):
    day: int
    start_minutes: int
    end_minutes: int


# Different hours for a date range (YYYY-MM-DD, in the page's time zone). Empty "intervals" means
# unavailable on those dates; otherwise they replace that day's weekly hours.
class BookingPageDateOverride(TypedDict):
    start_date: str
    end_date: str
    intervals: list[BookingPageTimeInterval]


BookingPageReminderMinutes = Literal[15, 60, 120, 1440, 2880]
BookingPageFollowUpMinutes = Literal[60, 1440]


class BookingPage(TypedDict):
    object: Literal["booking_page"]
    id: str
    mailbox: str
    slug: str
    url: str | None
    name: str
    description: str | None
    duration_minutes: int
    availability_days: list[int]
    window_start_minutes: int
    window_end_minutes: int
    timezone: str
    lock_timezone: bool
    buffer_minutes: int
    minimum_notice_minutes: int
    max_advance_days: int
    zoom_cloud_recording: bool
    zoom_meeting_summary: bool
    last_bookable_date: str | None
    redirect_url: str | None
    conferencing_provider: ConferencingProviderId | None
    active: bool
    # Email the page's mailbox when a visitor books, reschedules or cancels.
    notify_host: bool
    additional_attendees: list[str]
    # Visitors enter a code sent to their email before the booking is made.
    require_email_verification: bool
    questions: list[BookingPageQuestion]
    # Extra lengths a visitor can choose, ascending. Empty when the page offers one length.
    duration_options: list[int]
    # The effective weekly hours, derived from the legacy fields for pages that never set them.
    weekly_hours: list[BookingPageWeeklyInterval]
    date_overrides: list[BookingPageDateOverride]
    max_bookings_per_day: int | None
    max_bookings_per_week: int | None
    # Returns the largest preset at or below the first offset, with a minimum of 15 minutes.
    # None when reminders are off.
    reminder_minutes_before: BookingPageReminderMinutes | None
    reminders_minutes_before: list[int]
    follow_up_minutes_after: BookingPageFollowUpMinutes | None
    follow_up_message: str | None
    created_at: str
    updated_at: str


ListBookingPagesParams = PaginationParams


class _CreateBookingPageRequired(TypedDict):
    name: str
    mailbox: str
    slug: str
    # The default length. Must be one of "duration_options" when those are set.
    duration_minutes: int
    timezone: str


# Give either "weekly_hours" or "availability_days" with "window_start_minutes" and
# "window_end_minutes".
class CreateBookingPageParams(_CreateBookingPageRequired, total=False):
    availability_days: list[int]
    window_start_minutes: int
    window_end_minutes: int
    description: str | None
    lock_timezone: bool
    buffer_minutes: int
    minimum_notice_minutes: int
    max_advance_days: int
    zoom_cloud_recording: bool
    zoom_meeting_summary: bool
    last_bookable_date: str | None
    redirect_url: str | None
    conferencing_provider: ConferencingProviderId | None
    active: bool
    # Defaults to True.
    notify_host: bool
    additional_attendees: list[str]
    # Defaults to False.
    require_email_verification: bool
    # At most 10. Defaults to none.
    questions: list[BookingPageQuestionInput]
    # Extra lengths a visitor can choose, 5 to 480 minutes, at most 6.
    duration_options: list[int]
    # Wins over "availability_days" and the window fields, which the server derives from it.
    weekly_hours: list[BookingPageWeeklyInterval] | None
    # At most 100, non-overlapping.
    date_overrides: list[BookingPageDateOverride]
    # 1 to 100, or None for no cap. Counted in the page's time zone; the week starts on Monday.
    max_bookings_per_day: int | None
    max_bookings_per_week: int | None
    # Email the person who booked before the start or after the end. None turns it off.
    reminder_minutes_before: BookingPageReminderMinutes | list[int] | None
    follow_up_minutes_after: BookingPageFollowUpMinutes | None
    # Up to 2000 characters. Required when "follow_up_minutes_after" is set.
    follow_up_message: str | None


class DuplicateBookingPageParams(TypedDict, total=False):
    name: str
    slug: str
    zoom_cloud_recording: bool
    zoom_meeting_summary: bool
    last_bookable_date: str | None
    redirect_url: str | None


class UpdateBookingPageParams(TypedDict, total=False):
    name: str
    mailbox: str
    slug: str
    duration_minutes: int
    availability_days: list[int]
    window_start_minutes: int
    window_end_minutes: int
    timezone: str
    lock_timezone: bool
    description: str | None
    buffer_minutes: int
    minimum_notice_minutes: int
    max_advance_days: int
    zoom_cloud_recording: bool
    zoom_meeting_summary: bool
    last_bookable_date: str | None
    redirect_url: str | None
    conferencing_provider: ConferencingProviderId | None
    active: bool
    notify_host: bool
    additional_attendees: list[str]
    require_email_verification: bool
    # Replaces the whole list. Keep a question's "id" to keep it.
    questions: list[BookingPageQuestionInput]
    # Extra lengths a visitor can choose, 5 to 480 minutes, at most 6.
    duration_options: list[int]
    # Wins over "availability_days" and the window fields, which the server derives from it.
    weekly_hours: list[BookingPageWeeklyInterval] | None
    # At most 100, non-overlapping.
    date_overrides: list[BookingPageDateOverride]
    # 1 to 100, or None for no cap. Counted in the page's time zone; the week starts on Monday.
    max_bookings_per_day: int | None
    max_bookings_per_week: int | None
    # Email the person who booked before the start or after the end. None turns it off.
    reminder_minutes_before: BookingPageReminderMinutes | list[int] | None
    follow_up_minutes_after: BookingPageFollowUpMinutes | None
    # Up to 2000 characters. Required when "follow_up_minutes_after" is set.
    follow_up_message: str | None


class BookingPageSlot(TypedDict):
    start: str
    end: str


BookingPageSlots = TypedDict(
    "BookingPageSlots",
    {
        "object": Literal["booking_page_slots"],
        "booking_page_id": str,
        "timezone": str,
        "duration_minutes": int,
        "from": str,
        "to": str,
        "slots": list[BookingPageSlot],
    },
)

# ISO 8601 instants. "from" defaults to now, "to" to the end of the page's booking horizon.
# "duration" is a length the page offers, in minutes; it defaults to "duration_minutes".
GetBookingPageSlotsParams = TypedDict(
    "GetBookingPageSlotsParams", {"from": str, "to": str, "duration": int}, total=False
)
