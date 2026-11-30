from __future__ import annotations

from typing import Literal, TypedDict

from .common import PaginationParams
from .mailbox import InboxThreadAttentionState
from .message import Message, ReplyToMessageParams


class Thread(TypedDict):
    object: Literal["thread"]
    id: str
    conversation_id: str
    mailbox_id: str
    subject: str | None
    message_count: int
    latest_message: Message
    attention_state: InboxThreadAttentionState
    # When the conversation entered attention_state: for waiting_on_them, when your tracked
    # message went out; for follow_up_due, the follow-up date. None when not known.
    attention_since: str | None
    created_at: str
    updated_at: str


class ListThreadsParams(PaginationParams, total=False):
    """mailbox_id is required unless batch_id is given. With batch_id alone the list spans
    every mailbox the API key may read."""

    mailbox_id: str
    # Conversations that contain a message of this POST /messages/batch request.
    batch_id: str
    # One state or a list of states.
    attention_state: InboxThreadAttentionState | list[InboxThreadAttentionState]
    # ISO 8601 date-times with an offset. after is inclusive and before exclusive, compared with
    # attention_since, or the last message time when it is None.
    after: str
    before: str


class _GetThreadRequired(TypedDict):
    mailbox_id: str


class GetThreadParams(_GetThreadRequired, total=False):
    cursor: str
    limit: int


class ReplyToThreadParams(ReplyToMessageParams):
    mailbox_id: str
