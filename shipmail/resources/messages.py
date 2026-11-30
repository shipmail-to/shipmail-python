from __future__ import annotations

from typing import TYPE_CHECKING, Any
from urllib.parse import quote

from .._base_client import RequestOptions
from .._pagination import AsyncPage, SyncPage

if TYPE_CHECKING:
    from .._client import AsyncShipmail, Shipmail
    from .._types.common import MethodOptions, PaginatedResponse
    from .._types.message import (
        CalendarInvitationResponseResult,
        HeldMessage,
        ListMessageAnalyticsParams,
        ListMessagesParams,
        Message,
        MessageAnalyticsPage,
        MessageBatch,
        ReplyToMessageParams,
        RespondToInvitationParams,
        SendMessageBatchParams,
        SendMessageParams,
    )


class SyncMessages:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def send(
        self, params: SendMessageParams, options: MethodOptions | None = None
    ) -> Message | HeldMessage:
        return self._client.request(
            RequestOptions(method="POST", path="/messages", body=params, method_options=options)
        )

    def send_batch(
        self, params: SendMessageBatchParams, options: MethodOptions | None = None
    ) -> MessageBatch:
        """Send up to 50 messages in one request. Each item gets its own result, in request
        order: a Message, a HeldMessage or a MessageBatchItemError (check with is_held_message and
        is_message_batch_item_error). A refused item does not stop the others. Retrying with the
        same idempotency_key keeps the batch_id and never sends an item twice."""
        return self._client.request(
            RequestOptions(method="POST", path="/messages/batch", body=params, method_options=options)
        )

    def list(self, params: ListMessagesParams, options: MethodOptions | None = None) -> PaginatedResponse:
        return self._client.request(
            RequestOptions(
                method="GET",
                path="/messages",
                query={
                    "mailbox_id": params.get("mailbox_id"),
                    "client_reference": params.get("client_reference"),
                    "batch_id": params.get("batch_id"),
                    "cursor": params.get("cursor"),
                    "limit": params.get("limit"),
                },
                method_options=options,
            )
        )

    def list_auto_paginating(
        self,
        *,
        mailbox_id: str | None = None,
        client_reference: str | None = None,
        batch_id: str | None = None,
        limit: int | None = None,
    ) -> SyncPage[Any]:
        return SyncPage(
            self._client,
            "/messages",
            {
                "mailbox_id": mailbox_id,
                "client_reference": client_reference,
                "batch_id": batch_id,
                "limit": limit,
            },
        )

    def list_analytics(
        self,
        params: ListMessageAnalyticsParams | None = None,
        options: MethodOptions | None = None,
    ) -> MessageAnalyticsPage:
        params = params or {}
        return self._client.request(
            RequestOptions(
                method="GET",
                path="/messages/analytics",
                query={
                    "updated_after": params.get("updated_after"),
                    "updated_before": params.get("updated_before"),
                    "cursor": params.get("cursor"),
                    "limit": params.get("limit"),
                },
                method_options=options,
            )
        )

    def get(self, id: str, options: MethodOptions | None = None) -> Message:
        return self._client.request(
            RequestOptions(method="GET", path=f"/messages/{quote(id, safe='')}", method_options=options)
        )

    def reply(
        self, id: str, params: ReplyToMessageParams, options: MethodOptions | None = None
    ) -> Message | HeldMessage:
        return self._client.request(
            RequestOptions(
                method="POST", path=f"/messages/{quote(id, safe='')}/reply", body=params, method_options=options
            )
        )

    def respond_to_invitation(
        self, id: str, params: RespondToInvitationParams, options: MethodOptions | None = None
    ) -> CalendarInvitationResponseResult:
        """Accept, tentatively accept or decline the calendar invitation a received message carries."""
        return self._client.request(
            RequestOptions(
                method="POST", path=f"/messages/{quote(id, safe='')}/invitation", body=params, method_options=options
            )
        )


class AsyncMessages:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def send(
        self, params: SendMessageParams, options: MethodOptions | None = None
    ) -> Message | HeldMessage:
        return await self._client.request(
            RequestOptions(method="POST", path="/messages", body=params, method_options=options)
        )

    async def send_batch(
        self, params: SendMessageBatchParams, options: MethodOptions | None = None
    ) -> MessageBatch:
        """Send up to 50 messages in one request. Each item gets its own result, in request
        order: a Message, a HeldMessage or a MessageBatchItemError (check with is_held_message and
        is_message_batch_item_error). A refused item does not stop the others. Retrying with the
        same idempotency_key keeps the batch_id and never sends an item twice."""
        return await self._client.request(
            RequestOptions(method="POST", path="/messages/batch", body=params, method_options=options)
        )

    async def list(self, params: ListMessagesParams, options: MethodOptions | None = None) -> PaginatedResponse:
        return await self._client.request(
            RequestOptions(
                method="GET",
                path="/messages",
                query={
                    "mailbox_id": params.get("mailbox_id"),
                    "client_reference": params.get("client_reference"),
                    "batch_id": params.get("batch_id"),
                    "cursor": params.get("cursor"),
                    "limit": params.get("limit"),
                },
                method_options=options,
            )
        )

    def list_auto_paginating(
        self,
        *,
        mailbox_id: str | None = None,
        client_reference: str | None = None,
        batch_id: str | None = None,
        limit: int | None = None,
    ) -> AsyncPage[Any]:
        return AsyncPage(
            self._client,
            "/messages",
            {
                "mailbox_id": mailbox_id,
                "client_reference": client_reference,
                "batch_id": batch_id,
                "limit": limit,
            },
        )

    async def list_analytics(
        self,
        params: ListMessageAnalyticsParams | None = None,
        options: MethodOptions | None = None,
    ) -> MessageAnalyticsPage:
        params = params or {}
        return await self._client.request(
            RequestOptions(
                method="GET",
                path="/messages/analytics",
                query={
                    "updated_after": params.get("updated_after"),
                    "updated_before": params.get("updated_before"),
                    "cursor": params.get("cursor"),
                    "limit": params.get("limit"),
                },
                method_options=options,
            )
        )

    async def get(self, id: str, options: MethodOptions | None = None) -> Message:
        return await self._client.request(
            RequestOptions(method="GET", path=f"/messages/{quote(id, safe='')}", method_options=options)
        )

    async def reply(
        self, id: str, params: ReplyToMessageParams, options: MethodOptions | None = None
    ) -> Message | HeldMessage:
        return await self._client.request(
            RequestOptions(
                method="POST", path=f"/messages/{quote(id, safe='')}/reply", body=params, method_options=options
            )
        )

    async def respond_to_invitation(
        self, id: str, params: RespondToInvitationParams, options: MethodOptions | None = None
    ) -> CalendarInvitationResponseResult:
        """Accept, tentatively accept or decline the calendar invitation a received message carries."""
        return await self._client.request(
            RequestOptions(
                method="POST", path=f"/messages/{quote(id, safe='')}/invitation", body=params, method_options=options
            )
        )
