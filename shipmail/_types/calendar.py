from __future__ import annotations

from typing import Literal, TypedDict

from .common import PaginationParams

CalendarEventStatus = Literal["confirmed", "tentative", "cancelled"]
CalendarFreeBusyStatus = Literal["free", "busy"]
CalendarEventPrivacy = Literal["public", "private", "secret"]
CalendarInvitationLanguage = Literal["en", "fr", "es"]
RecurrenceFrequency = Literal[
    "yearly", "monthly", "weekly", "daily", "hourly", "minutely", "secondly"
]
Weekday = Literal["mo", "tu", "we", "th", "fr", "sa", "su"]


class _RecurrenceNDayRequired(TypedDict):
    day: Weekday


class RecurrenceNDay(_RecurrenceNDayRequired, total=False):
    nth_of_period: int


class _RecurrenceRequired(TypedDict):
    frequency: RecurrenceFrequency


class Recurrence(_RecurrenceRequired, total=False):
    """A create, or an update that changes start, duration or recurrence, is
    refused with 422 when one occurrence lasts longer than the time until the
    next one, or when until is before start."""

    interval: int
    count: int
    until: str
    by_day: list[RecurrenceNDay]


class Reminder(TypedDict):
    minutes_before: int


class _CalendarAttendeeInputRequired(TypedDict):
    email: str


class CalendarAttendeeInput(_CalendarAttendeeInputRequired, total=False):
    name: str


class CalendarPerson(TypedDict):
    email: str
    name: str | None


class CalendarAttendee(CalendarPerson):
    status: Literal["needs-action", "accepted", "declined", "tentative"]


CalendarInvitationSkipReason = Literal["send_invitations_false", "send_guest_updates_false"]


class CalendarInvitationOutcome(TypedDict):
    recipient: str
    status: Literal["sent", "failed", "unknown"]


class CalendarInvitationSkip(TypedDict):
    # An attendee who was not emailed because the request turned invitations or updates off.
    recipient: str
    reason: CalendarInvitationSkipReason


class CalendarEvent(TypedDict):
    object: Literal["calendar_event"]
    id: str
    revision: str
    mailbox: str
    calendar_id: str | None
    uid: str | None
    title: str | None
    # The language guests get: the one saved on the event, else the mailbox owner's.
    invitation_language: CalendarInvitationLanguage
    description: str | None
    location: str | None
    video_url: str | None
    all_day: bool
    start: str
    end: str
    timezone: str | None
    duration: str | None
    status: CalendarEventStatus | None
    free_busy_status: CalendarFreeBusyStatus | None
    privacy: CalendarEventPrivacy | None
    color: str | None
    recurrence: Recurrence | None
    recurrence_id: str | None
    reminders: list[Reminder]
    organizer: CalendarPerson | None
    attendees: list[CalendarAttendee]
    created_at: str | None
    updated_at: str | None
    # True for an event of a subscribed calendar (an xevt_ id). Only its free_busy_status can be
    # updated, and it cannot be deleted.
    read_only: bool


CalendarKind = Literal["mailbox", "subscription"]


class MailboxCalendar(TypedDict):
    object: Literal["calendar"]
    id: str
    kind: Literal["mailbox"]
    mailbox: str
    name: str
    color: str | None
    is_default: bool
    read_only: bool


# A calendar the mailbox owner subscribed to by address, listed only for a credential acting for
# that owner. Read-only; its address is never returned.
class SubscribedCalendar(TypedDict):
    object: Literal["calendar"]
    id: str
    kind: Literal["subscription"]
    mailbox: str
    name: str
    color: str | None
    is_default: Literal[False]
    read_only: Literal[True]
    blocks_time: bool
    shows_titles: bool
    status: Literal["pending", "active"]
    events_ready: bool
    last_synced_at: str | None
    sync_failing: bool


CalendarSummary = MailboxCalendar | SubscribedCalendar


class CalendarList(TypedDict):
    data: list[CalendarSummary]


class ListCalendarsParams(TypedDict):
    mailbox: str


class CalendarEventMutationResult(CalendarEvent):
    invitation_outcomes: list[CalendarInvitationOutcome]
    # Attendees who were not emailed because the request turned sending off. Never retried.
    invitation_skipped: list[CalendarInvitationSkip]
    invitation_failures: list[str]


class CalendarAvailabilitySlot(TypedDict):
    start: str
    end: str


# `from` is a Python keyword, so these dicts use the functional TypedDict syntax.
CalendarAvailability = TypedDict(
    "CalendarAvailability",
    {
        "object": Literal["calendar_availability"],
        "mailbox": str,
        "from": str,
        "to": str,
        "duration_minutes": int,
        "timezone": str,
        "slots": list[CalendarAvailabilitySlot],
    },
)

_ListCalendarEventsRequired = TypedDict(
    "_ListCalendarEventsRequired",
    {"mailbox": str, "from": str, "to": str},
)


class ListCalendarEventsParams(_ListCalendarEventsRequired, PaginationParams, total=False):
    expand: bool
    calendar_id: str
    q: str
    """Search text, 1 to 200 characters after trimming. Every word must match the start of a word in
    the title, description, location or an attendee name or address, ignoring case and accents."""


class GetCalendarEventParams(TypedDict):
    mailbox: str


class DeleteCalendarEventParams(TypedDict):
    mailbox: str


class _CreateCalendarEventRequired(TypedDict):
    mailbox: str
    title: str
    start: str


class CreateCalendarEventParams(_CreateCalendarEventRequired, total=False):
    operation_key: str
    send_invitations: bool
    calendar_id: str
    invitation_language: CalendarInvitationLanguage
    description: str
    # A timed event without one uses the calendar time zone of the person behind the credential,
    # then the organization's default_timezone, then Etc/UTC.
    timezone: str
    duration: str
    all_day: bool
    location: str
    conferencing_provider: Literal["google_meet"]
    video_url: str
    color: str
    status: CalendarEventStatus
    free_busy_status: CalendarFreeBusyStatus
    privacy: CalendarEventPrivacy
    recurrence: Recurrence
    reminders: list[Reminder]
    attendees: list[CalendarAttendeeInput]


class _UpdateCalendarEventRequired(TypedDict):
    mailbox: str


class UpdateCalendarEventParams(_UpdateCalendarEventRequired, total=False):
    operation_key: str
    expected_revision: str
    send_guest_updates: bool
    title: str
    invitation_language: CalendarInvitationLanguage
    description: str | None
    start: str
    timezone: str | None
    duration: str
    all_day: bool
    location: str | None
    video_url: str | None
    color: str
    status: CalendarEventStatus
    free_busy_status: CalendarFreeBusyStatus
    privacy: CalendarEventPrivacy
    recurrence: Recurrence | None
    reminders: list[Reminder] | None
    attendees: list[CalendarAttendeeInput]


_CalendarAvailabilityRequired = TypedDict(
    "_CalendarAvailabilityRequired",
    {"mailbox": str, "from": str, "to": str},
)


class CalendarAvailabilityParams(_CalendarAvailabilityRequired, total=False):
    duration: int
    interval: int
    # Defaults to the calendar time zone of the person behind the credential, then the
    # organization's default_timezone, then Etc/UTC.
    timezone: str
    days: list[int]
    window_start: int
    window_end: int
    buffer: int
    minimum_notice: int
