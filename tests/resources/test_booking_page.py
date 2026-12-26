from __future__ import annotations

import json

import httpx
import pytest

from tests.conftest import json_response, make_async_client, make_client

mock_page = {
    "object": "booking_page",
    "id": "bkp_1",
    "mailbox": "orders@papertrail-studio.test",
    "slug": "intro",
    "url": "https://shipmail.to/book/acme/intro",
    "name": "Intro",
    "description": None,
    "duration_minutes": 30,
    "availability_days": [1, 2, 3, 4, 5],
    "window_start_minutes": 540,
    "window_end_minutes": 1020,
    "timezone": "America/New_York",
    "lock_timezone": False,
    "buffer_minutes": 0,
    "minimum_notice_minutes": 0,
    "max_advance_days": 30,
    "zoom_cloud_recording": True,
    "zoom_meeting_summary": False,
    "last_bookable_date": "2027-01-05",
    "redirect_url": "https://example.com/thanks",
    "conferencing_provider": "zoom",
    "active": True,
    "notify_host": True,
    "require_email_verification": False,
    "questions": [{"id": "q_company", "label": "Company", "type": "text", "required": False}],
    "duration_options": [],
    "weekly_hours": [
        {"day": day, "start_minutes": 540, "end_minutes": 1020} for day in [1, 2, 3, 4, 5]
    ],
    "date_overrides": [],
    "max_bookings_per_day": None,
    "max_bookings_per_week": None,
    "reminder_minutes_before": None,
    "reminders_minutes_before": [],
    "follow_up_minutes_after": None,
    "follow_up_message": None,
    "created_at": "2026-01-01T00:00:00Z",
    "updated_at": "2026-01-01T00:00:00Z",
}


class TestCreate:
    def test_sends_post_booking_pages(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.method == "POST"
            assert request.url.path == "/v1/booking-pages"
            body = json.loads(request.content)
            assert body["slug"] == "intro"
            assert body["conferencing_provider"] == "google_meet"
            assert body["lock_timezone"] is True
            assert body["notify_host"] is False
            assert body["require_email_verification"] is True
            assert body["questions"] == [{"label": "Company", "type": "text"}]
            return json_response(mock_page, 201)

        client = make_client(handler)
        page = client.booking_pages.create(
            {
                "name": "Intro",
                "mailbox": "orders@papertrail-studio.test",
                "slug": "intro",
                "duration_minutes": 30,
                "availability_days": [1, 2, 3, 4, 5],
                "window_start_minutes": 540,
                "window_end_minutes": 1020,
                "timezone": "America/New_York",
                "lock_timezone": True,
                "conferencing_provider": "google_meet",
                "notify_host": False,
                "require_email_verification": True,
                "questions": [{"label": "Company", "type": "text"}],
            }
        )
        assert page["id"] == "bkp_1"
        assert page["conferencing_provider"] == "zoom"
        assert page["notify_host"] is True
        assert page["require_email_verification"] is False
        assert page["questions"][0]["id"] == "q_company"


class TestList:
    def test_sends_get_booking_pages(self) -> None:
        response = {"data": [mock_page], "pagination": {"next_cursor": None, "has_more": False}}

        def handler(request: httpx.Request) -> httpx.Response:
            assert request.method == "GET"
            assert request.url.path == "/v1/booking-pages"
            return json_response(response)

        client = make_client(handler)
        result = client.booking_pages.list()
        assert result["data"][0]["id"] == "bkp_1"


class TestGet:
    def test_sends_get_booking_pages_id(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.method == "GET"
            assert request.url.path == "/v1/booking-pages/bkp_1"
            return json_response(mock_page)

        client = make_client(handler)
        page = client.booking_pages.get("bkp_1")
        assert page["id"] == "bkp_1"


mock_slots = {
    "object": "booking_page_slots",
    "booking_page_id": "bkp_1",
    "timezone": "Europe/Lisbon",
    "duration_minutes": 30,
    "from": "2026-11-09T00:00:00.000Z",
    "to": "2026-11-16T00:00:00.000Z",
    "slots": [{"start": "2026-11-09T09:00:00.000Z", "end": "2026-11-09T09:30:00.000Z"}],
}


def _slots_handler(request: httpx.Request) -> httpx.Response:
    assert request.method == "GET"
    assert request.url.path == "/v1/booking-pages/bkp_1/slots"
    assert request.url.params["from"] == "2026-11-09T00:00:00Z"
    assert "to" not in request.url.params
    assert "duration" not in request.url.params
    return json_response(mock_slots)


class TestSlotsDuration:
    def test_sends_duration(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.url.params["duration"] == "60"
            return json_response({**mock_slots, "duration_minutes": 60})

        client = make_client(handler)
        result = client.booking_pages.slots("bkp_1", {"duration": 60})
        assert result["duration_minutes"] == 60

    @pytest.mark.asyncio
    async def test_async_sends_duration(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.url.params["duration"] == "15"
            return json_response({**mock_slots, "duration_minutes": 15})

        client = make_async_client(handler)
        result = await client.booking_pages.slots("bkp_1", {"duration": 15})
        assert result["duration_minutes"] == 15


class TestSchedulingFields:
    def test_create_sends_lengths_hours_overrides_limits_and_emails(self) -> None:
        params = {
            "name": "Consult",
            "mailbox": "orders@papertrail-studio.test",
            "slug": "consult",
            "duration_minutes": 30,
            "duration_options": [15, 30, 60],
            "timezone": "Europe/Lisbon",
            "weekly_hours": [
                {"day": 1, "start_minutes": 540, "end_minutes": 720},
                {"day": 1, "start_minutes": 780, "end_minutes": 1020},
            ],
            "date_overrides": [
                {"start_date": "2026-12-24", "end_date": "2026-12-26", "intervals": []}
            ],
            "max_bookings_per_day": 4,
            "max_bookings_per_week": 12,
            "reminder_minutes_before": 1440,
            "follow_up_minutes_after": 60,
            "follow_up_message": "Thanks for your time.",
        }

        def handler(request: httpx.Request) -> httpx.Response:
            assert json.loads(request.content) == params
            return json_response({**mock_page, **params}, 201)

        client = make_client(handler)
        page = client.booking_pages.create(
            {
                "name": "Consult",
                "mailbox": "orders@papertrail-studio.test",
                "slug": "consult",
                "duration_minutes": 30,
                "duration_options": [15, 30, 60],
                "timezone": "Europe/Lisbon",
                "weekly_hours": [
                    {"day": 1, "start_minutes": 540, "end_minutes": 720},
                    {"day": 1, "start_minutes": 780, "end_minutes": 1020},
                ],
                "date_overrides": [
                    {"start_date": "2026-12-24", "end_date": "2026-12-26", "intervals": []}
                ],
                "max_bookings_per_day": 4,
                "max_bookings_per_week": 12,
                "reminder_minutes_before": 1440,
                "follow_up_minutes_after": 60,
                "follow_up_message": "Thanks for your time.",
            }
        )
        assert page["duration_options"] == [15, 30, 60]
        assert page["reminder_minutes_before"] == 1440

    @pytest.mark.asyncio
    async def test_async_update_turns_limits_and_emails_off(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert json.loads(request.content) == {
                "max_bookings_per_week": None,
                "reminder_minutes_before": None,
                "follow_up_minutes_after": None,
                "follow_up_message": None,
            }
            return json_response(mock_page)

        client = make_async_client(handler)
        page = await client.booking_pages.update(
            "bkp_1",
            {
                "max_bookings_per_week": None,
                "reminder_minutes_before": None,
                "follow_up_minutes_after": None,
                "follow_up_message": None,
            },
        )
        assert page["max_bookings_per_week"] is None


class TestSlots:
    def test_sends_get_booking_pages_id_slots(self) -> None:
        client = make_client(_slots_handler)
        result = client.booking_pages.slots("bkp_1", {"from": "2026-11-09T00:00:00Z"})
        assert result["timezone"] == "Europe/Lisbon"
        assert result["slots"][0]["end"] == "2026-11-09T09:30:00.000Z"

    @pytest.mark.asyncio
    async def test_async_sends_get_booking_pages_id_slots(self) -> None:
        client = make_async_client(_slots_handler)
        result = await client.booking_pages.slots("bkp_1", {"from": "2026-11-09T00:00:00Z"})
        assert result["booking_page_id"] == "bkp_1"


class TestDuplicate:
    def test_duplicates_without_overrides(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.method == "POST"
            assert request.url.path == "/v1/booking-pages/bkp_1/duplicate"
            assert json.loads(request.content) == {}
            return json_response({**mock_page, "active": False})

        page = make_client(handler).booking_pages.duplicate("bkp_1")
        assert page["zoom_cloud_recording"] is True
        assert page["zoom_meeting_summary"] is False
        assert page["last_bookable_date"] == "2027-01-05"
        assert page["redirect_url"] == "https://example.com/thanks"

    @pytest.mark.asyncio
    async def test_async_clears_redirect(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.method == "POST"
            assert request.url.path == "/v1/booking-pages/bkp_1/duplicate"
            assert json.loads(request.content) == {"redirect_url": None}
            return json_response({**mock_page, "active": False, "redirect_url": None})

        page = await make_async_client(handler).booking_pages.duplicate("bkp_1", {"redirect_url": None})
        assert page["redirect_url"] is None


class TestUpdate:
    def test_sends_patch_booking_pages_id(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.method == "PATCH"
            assert request.url.path == "/v1/booking-pages/bkp_1"
            body = json.loads(request.content)
            assert body == {"conferencing_provider": None}
            return json_response({**mock_page, "conferencing_provider": None})

        client = make_client(handler)
        page = client.booking_pages.update("bkp_1", {"conferencing_provider": None})
        assert page["conferencing_provider"] is None

    @pytest.mark.asyncio
    async def test_async_replaces_questions(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.method == "PATCH"
            body = json.loads(request.content)
            assert body == {
                "notify_host": False,
                "questions": [
                    {"id": "q_company", "label": "Company", "type": "text", "required": True},
                    {"label": "Phone", "type": "phone"},
                ],
            }
            return json_response({**mock_page, "notify_host": False})

        client = make_async_client(handler)
        page = await client.booking_pages.update(
            "bkp_1",
            {
                "notify_host": False,
                "questions": [
                    {"id": "q_company", "label": "Company", "type": "text", "required": True},
                    {"label": "Phone", "type": "phone"},
                ],
            },
        )
        assert page["notify_host"] is False


class TestDelete:
    def test_sends_delete_booking_pages_id(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.method == "DELETE"
            assert request.url.path == "/v1/booking-pages/bkp_1"
            return httpx.Response(204)

        client = make_client(handler)
        assert client.booking_pages.delete("bkp_1") is None
