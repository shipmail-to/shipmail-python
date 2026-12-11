from __future__ import annotations

import json

import httpx
import pytest

from shipmail import WEBHOOK_DELIVERY_EVENT_TYPES, WEBHOOK_EVENT_TYPES, SaveNewsletterFlowDraftParams
from tests.conftest import json_response, make_async_client, make_client

BASE = "/v1/newsletter-flows"
ID = "nwsflow_1"
FLOW = f"{BASE}/{ID}"
CREATE = {"audience_id": "aud_1", "name": "Welcome", "template": "welcome_series"}
DRAFT: SaveNewsletterFlowDraftParams = {"revision": 1, "graph": {"trigger": {"kind": "subscribed"}, "first": "stp_000000000001", "steps": {
    "stp_000000000001": {
        "kind": "condition", "condition": {"kind": "clicked", "stepId": None},
        "yes": "stp_000000000002", "no": None, "then": "stp_000000000003",
    },
    "stp_000000000002": {"kind": "exit"},
    "stp_000000000003": {"kind": "wait", "minutes": 60, "from": "last_email", "next": "stp_000000000004"},
    "stp_000000000004": {"kind": "set_field", "key": "plan", "value": "pro", "next": None},
}}}
PUBLISH = {"revision": 2, "email_updated_at": {"nws_1": "2026-11-25T10:00:00.000Z"}, "move_runs": False}
EMAIL = {"subject": "Welcome", "content_markdown": "Thanks for subscribing."}
START = {"subscriber_ids": ["audmem_1", "audmem_2"]}
RESULT = {"data": [{"subscriber_id": "audmem_1", "status": "started"}, {
    "subscriber_id": "audmem_2", "status": "refused_by_key",
}]}

CASES = [
    ("list", ({"audience_id": "aud_1"},), "GET", BASE, {"audience_id": "aud_1"}, None),
    ("create", (CREATE,), "POST", BASE, {}, CREATE),
    ("get", (ID,), "GET", FLOW, {}, None),
    ("update", (ID, {"status": "on"}), "PATCH", FLOW, {}, {"status": "on"}),
    ("delete", (ID,), "DELETE", FLOW, {}, None),
    ("save_draft", (ID, DRAFT), "PUT", f"{FLOW}/draft", {}, DRAFT),
    ("publish", (ID, PUBLISH), "POST", f"{FLOW}/publish", {}, PUBLISH),
    ("resume", (ID,), "POST", f"{FLOW}/resume", {}, None),
    ("create_email", (ID, EMAIL), "POST", f"{FLOW}/emails", {}, EMAIL),
    ("update_email", (ID, "nws_1", {"preview_text": None}), "PATCH", f"{FLOW}/emails/nws_1", {}, {
        "preview_text": None,
    }),
    ("stats", (ID, {"version_id": "nwsflv_1"}), "GET", f"{FLOW}/stats", {"version_id": "nwsflv_1"}, None),
    ("list_runs", (ID, {"state": "waiting", "limit": 25}), "GET", f"{FLOW}/runs", {
        "state": "waiting", "limit": "25",
    }, None),
    ("start_runs", (ID, START), "POST", f"{FLOW}/runs", {}, START),
    ("stop_run", (ID, "nwsrun_1"), "DELETE", f"{FLOW}/runs/nwsrun_1", {}, None),
]


@pytest.mark.parametrize("async_client", [False, True], ids=["sync", "async"])
async def test_newsletter_flow_requests(async_client: bool) -> None:
    for name, args, method, path, query, body in CASES:
        def handler(request: httpx.Request) -> httpx.Response:
            assert request.method == method
            assert request.url.path == path
            assert dict(request.url.params) == query
            assert (json.loads(request.content) if request.content else None) == body
            if method == "DELETE":
                return httpx.Response(204)
            if name == "start_runs":
                return json_response(RESULT)
            return json_response({})

        if async_client:
            async with make_async_client(handler) as client:
                result = await getattr(client.newsletter_flows, name)(*args)
        else:
            with make_client(handler) as client:
                result = getattr(client.newsletter_flows, name)(*args)
        if method == "DELETE":
            assert result is None
        elif name == "start_runs":
            assert result == RESULT


def test_newsletter_flow_webhook_events() -> None:
    for event in ("newsletter_flow.run_finished", "newsletter_flow.run_stopped"):
        assert event in WEBHOOK_EVENT_TYPES
        assert event in WEBHOOK_DELIVERY_EVENT_TYPES
