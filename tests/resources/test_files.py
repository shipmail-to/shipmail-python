import base64
import hashlib
import json

import httpx
import pytest

from shipmail import AsyncShipmail, Shipmail, ShipmailError
from tests.conftest import json_response, make_async_client, make_client

ITEM = {"object": "file_item", "id": "dri_upload000001", "status": "ready"}
PAGE = {"data": [], "pagination": {"next_cursor": None, "has_more": False, "limit": 10}}


def md5(data: bytes) -> str:
    return base64.b64encode(hashlib.md5(data).digest()).decode("ascii")


def item_handler(request: httpx.Request) -> httpx.Response:
    return json_response(PAGE if request.url.path == "/v1/files" else ITEM)


def test_items() -> None:
    sent: list[tuple[str, str, bytes]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        sent.append((request.method, str(request.url), request.content))
        return item_handler(request)

    with make_client(handler) as client:
        assert client.files.list({"folder_id": "dri_folder000001", "limit": 10}) == PAGE
        client.files.get("dri_file0000001")
        client.files.create_folder({"name": "Q1", "parent_id": None})
        client.files.update("dri_file0000001", {"parent_id": None})
        assert client.files.trash("dri_file0000001") == ITEM
    assert sent == [
        ("GET", "https://api.test.com/v1/files?folder_id=dri_folder000001&limit=10", b""),
        ("GET", "https://api.test.com/v1/files/dri_file0000001", b""),
        ("POST", "https://api.test.com/v1/files/folders", b'{"name":"Q1","parent_id":null}'),
        ("PATCH", "https://api.test.com/v1/files/dri_file0000001", b'{"parent_id":null}'),
        ("DELETE", "https://api.test.com/v1/files/dri_file0000001", b""),
    ]


def download_handler(request: httpx.Request) -> httpx.Response:
    if request.url.host == "storage.test":
        assert "authorization" not in request.headers
        return httpx.Response(200, content=b"hello")
    assert request.headers["accept"] == "application/json"
    return json_response(
        {"object": "file_download", "url": "https://storage.test/o?sig=1", "expires_at": "2026-12-07T10:05:00Z"}
    )


def test_download() -> None:
    with make_client(download_handler) as client:
        assert client.files.download("dri_file0000001") == b"hello"


async def test_async_download() -> None:
    async with make_async_client(download_handler) as client:
        assert await client.files.download("dri_file0000001") == b"hello"


def upload_handler(parts: list[tuple[int, str, bytes]], fail_put: bool = False):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "storage.test":
            assert "authorization" not in request.headers
            assert request.method == "PUT"
            parts.append((int(request.url.path.rsplit("/", 1)[1]), request.headers["content-md5"], request.content))
            return httpx.Response(403 if fail_put else 200)
        if request.url.path == "/v1/files/uploads":
            assert json.loads(request.content) == {"name": "a.txt", "size_bytes": 10, "content_type": "text/plain"}
            return json_response(
                {
                    "object": "file_upload",
                    "id": "dri_upload000001",
                    "item": {**ITEM, "status": "pending"},
                    "part_size_bytes": 4,
                    "part_count": 3,
                    "expires_at": "2026-12-07T16:00:00Z",
                },
                201,
            )
        if request.url.path.endswith("/parts"):
            body = json.loads(request.content)
            return json_response(
                {
                    "object": "file_upload_part",
                    "part_number": body["part_number"],
                    "method": "PUT",
                    "url": f"https://storage.test/part/{body['part_number']}",
                    "size_bytes": 4,
                    "headers": {"Content-MD5": body["content_md5"]},
                }
            )
        if request.method == "DELETE":
            return httpx.Response(204)
        assert request.url.path == "/v1/files/uploads/dri_upload000001/complete"
        return json_response(ITEM)

    return handler


def test_upload_sends_each_part_with_its_md5() -> None:
    parts: list[tuple[int, str, bytes]] = []
    with make_client(upload_handler(parts)) as client:
        assert client.files.upload("a.txt", b"abcdefghij", content_type="text/plain") == ITEM
    assert parts == [(1, md5(b"abcd"), b"abcd"), (2, md5(b"efgh"), b"efgh"), (3, md5(b"ij"), b"ij")]


async def test_async_upload() -> None:
    parts: list[tuple[int, str, bytes]] = []
    async with make_async_client(upload_handler(parts)) as client:
        assert await client.files.upload("a.txt", b"abcdefghij", content_type="text/plain") == ITEM
    assert [number for number, _, _ in parts] == [1, 2, 3]


def test_failed_part_cancels_the_upload() -> None:
    parts: list[tuple[int, str, bytes]] = []
    with make_client(upload_handler(parts, fail_put=True)) as client:
        with pytest.raises(ShipmailError, match="Upload of part 1 failed with status 403"):
            client.files.upload("a.txt", b"abcdefghij", content_type="text/plain")
    assert len(parts) == 1


def storage_timeouts(timeouts: list[float]):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "storage.test":
            timeouts.append(request.extensions["timeout"]["read"])
        return download_handler(request)

    return handler


def test_download_uses_the_client_timeout() -> None:
    timeouts: list[float] = []
    with make_client(storage_timeouts(timeouts), timeout=7.0) as client:
        client.files.download("dri_file0000001")
        client.files.download("dri_file0000001", {"timeout": 3.0})
    assert timeouts == [7.0, 3.0]


async def test_async_download_uses_the_client_timeout() -> None:
    timeouts: list[float] = []
    async with make_async_client(storage_timeouts(timeouts), timeout=7.0) as client:
        await client.files.download("dri_file0000001")
    assert timeouts == [7.0]


def test_upload_sends_no_idempotency_key_and_keeps_the_timeout() -> None:
    parts: list[tuple[int, str, bytes]] = []
    keys: list[str | None] = []
    timeouts: list[float] = []
    inner = upload_handler(parts)

    def handler(request: httpx.Request) -> httpx.Response:
        keys.append(request.headers.get("idempotency-key"))
        if request.url.host == "storage.test":
            timeouts.append(request.extensions["timeout"]["read"])
        return inner(request)

    with make_client(handler, timeout=9.0) as client:
        client.files.upload("a.txt", b"abcdefghij", content_type="text/plain", options={"idempotency_key": "k"})
    assert keys == [None] * 8
    assert timeouts == [9.0, 9.0, 9.0]


def key_recorder(keys: list[str | None]):
    inner = upload_handler([])

    def handler(request: httpx.Request) -> httpx.Response:
        keys.append(request.headers.get("idempotency-key"))
        return inner(request)

    return handler


def test_upload_drops_idempotency_key_headers() -> None:
    keys: list[str | None] = []
    options = {"headers": {"idempotency-key": "header-key"}}
    with Shipmail(
        "sm_live_test_key",
        base_url="https://api.test.com/v1",
        max_retries=0,
        default_headers={"Idempotency-Key": "default-key"},
        transport=httpx.MockTransport(key_recorder(keys)),
    ) as client:
        client.files.upload("a.txt", b"abcdefghij", content_type="text/plain", options=options)
    assert keys == [None] * 8


async def test_async_upload_drops_idempotency_key_headers() -> None:
    keys: list[str | None] = []
    options = {"headers": {"Idempotency-Key": "header-key"}, "idempotency_key": "option-key"}
    async with AsyncShipmail(
        "sm_live_test_key",
        base_url="https://api.test.com/v1",
        max_retries=0,
        default_headers={"Idempotency-Key": "default-key"},
        transport=httpx.MockTransport(key_recorder(keys)),
    ) as client:
        await client.files.upload("a.txt", b"abcdefghij", content_type="text/plain", options=options)
    assert keys == [None] * 8


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_failed_upload_keeps_organization_on_cancel(asynchronous: bool) -> None:
    requests: list[httpx.Request] = []
    inner = upload_handler([], fail_put=True)

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return inner(request)

    options = {"headers": {"X-Shipmail-Organization": "org_requested", "Idempotency-Key": "old"}}
    with pytest.raises(ShipmailError, match="Upload of part 1 failed with status 403"):
        if asynchronous:
            async with make_async_client(handler) as client:
                await client.files.upload("a.txt", b"abcdefghij", content_type="text/plain", options=options)
        else:
            with make_client(handler) as client:
                client.files.upload("a.txt", b"abcdefghij", content_type="text/plain", options=options)
    assert requests[-1].method == "DELETE"
    assert requests[-1].url.path == "/v1/files/uploads/dri_upload000001"
    assert requests[-1].headers["X-Shipmail-Organization"] == "org_requested"
    assert "Idempotency-Key" not in requests[-1].headers
    assert requests[-2].url.host == "storage.test"
    assert "X-Shipmail-Organization" not in requests[-2].headers
