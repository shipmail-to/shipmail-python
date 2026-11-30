from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any
from urllib.parse import quote

from .._base_client import RequestOptions
from .._pagination import AsyncPage, SyncPage

if TYPE_CHECKING:
    from .._client import AsyncShipmail, Shipmail
    from .._types.common import MethodOptions, PaginatedResponse
    from .._types.message import HeldMessage, Message
    from .._types.mailbox import InboxThreadAttentionState
    from .._types.thread import GetThreadParams, ListThreadsParams, ReplyToThreadParams


_LIST_KEYS = ("mailbox_id", "batch_id", "attention_state", "after", "before", "limit")


def _list_query(values: Mapping[str, Any]) -> dict[str, Any]:
    return {key: values.get(key) for key in _LIST_KEYS}


def _params_query(params: ListThreadsParams) -> dict[str, Any]:
    return {**_list_query(params), "cursor": params.get("cursor")}


class SyncThreads:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def list(self, params: ListThreadsParams, options: MethodOptions | None = None) -> PaginatedResponse:
        return self._client.request(RequestOptions(
            method="GET",
            path="/threads",
            query=_params_query(params),
            method_options=options,
        ))

    def list_auto_paginating(
        self,
        *,
        mailbox_id: str | None = None,
        batch_id: str | None = None,
        attention_state: InboxThreadAttentionState | list[InboxThreadAttentionState] | None = None,
        after: str | None = None,
        before: str | None = None,
        limit: int | None = None,
    ) -> SyncPage[Any]:
        """mailbox_id is required unless batch_id is given."""
        return SyncPage(
            self._client,
            "/threads",
            _list_query(
                dict(
                    mailbox_id=mailbox_id,
                    batch_id=batch_id,
                    attention_state=attention_state,
                    after=after,
                    before=before,
                    limit=limit,
                )
            ),
        )

    def get(self, id: str, params: GetThreadParams, options: MethodOptions | None = None) -> PaginatedResponse:
        return self._client.request(RequestOptions(
            method="GET",
            path=f"/threads/{quote(id, safe='')}",
            query={
                "mailbox_id": params.get("mailbox_id"),
                "cursor": params.get("cursor"),
                "limit": params.get("limit"),
            },
            method_options=options,
        ))

    def reply(
        self, id: str, params: ReplyToThreadParams, options: MethodOptions | None = None
    ) -> Message | HeldMessage:
        return self._client.request(RequestOptions(method="POST", path=f"/threads/{quote(id, safe='')}/reply", body=params, method_options=options))


class AsyncThreads:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def list(self, params: ListThreadsParams, options: MethodOptions | None = None) -> PaginatedResponse:
        return await self._client.request(RequestOptions(
            method="GET",
            path="/threads",
            query=_params_query(params),
            method_options=options,
        ))

    def list_auto_paginating(
        self,
        *,
        mailbox_id: str | None = None,
        batch_id: str | None = None,
        attention_state: InboxThreadAttentionState | list[InboxThreadAttentionState] | None = None,
        after: str | None = None,
        before: str | None = None,
        limit: int | None = None,
    ) -> AsyncPage[Any]:
        """mailbox_id is required unless batch_id is given."""
        return AsyncPage(
            self._client,
            "/threads",
            _list_query(
                dict(
                    mailbox_id=mailbox_id,
                    batch_id=batch_id,
                    attention_state=attention_state,
                    after=after,
                    before=before,
                    limit=limit,
                )
            ),
        )

    async def get(self, id: str, params: GetThreadParams, options: MethodOptions | None = None) -> PaginatedResponse:
        return await self._client.request(RequestOptions(
            method="GET",
            path=f"/threads/{quote(id, safe='')}",
            query={
                "mailbox_id": params.get("mailbox_id"),
                "cursor": params.get("cursor"),
                "limit": params.get("limit"),
            },
            method_options=options,
        ))

    async def reply(
        self, id: str, params: ReplyToThreadParams, options: MethodOptions | None = None
    ) -> Message | HeldMessage:
        return await self._client.request(RequestOptions(method="POST", path=f"/threads/{quote(id, safe='')}/reply", body=params, method_options=options))
