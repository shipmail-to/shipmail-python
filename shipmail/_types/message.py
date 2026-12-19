from __future__ import annotations

from typing import Literal, TypeGuard, TypedDict, Union

from .common import (
    ApiErrorInfo,
    DataMode,
    EmailRecipient,
    EmailRecipientInput,
    MessageSource,
    MessageStatus,
    PaginationParams,
    SandboxOutcome,
)
from .template import SendMessageTemplate


class AttachmentMetadata(TypedDict):
    filename: str
    size: int
    content_type: str


class MessageRuleDisposition(TypedDict):
    matched_rule_ids: list[str]
    stop_rule_id: str | None


SendArchiveStatus = Literal["not_requested", "pending", "done", "failed", "cancelled"]


class _MessageRequired(TypedDict):
    object: Literal["message"]
    id: str
    mailbox_id: str
    thread_id: str | None
    conversation_id: str | None
    source_rfc_message_id: str | None
    delivered_rfc_message_id: str | None
    client_reference: str | None
    # The POST /messages/batch request this message came from, or None.
    batch_id: str | None
    metadata: dict[str, str | int | float | bool | None]
    headers: list[OutboundHeader]
    subject: str | None
    from_address: str | None
    to_addresses: list[EmailRecipient] | None
    cc_addresses: list[EmailRecipient] | None
    bcc_addresses: list[EmailRecipient] | None
    attachments: list[AttachmentMetadata] | None
    source: MessageSource
    mode: DataMode
    status: MessageStatus
    rule_disposition: MessageRuleDisposition | None
    scheduled_at: str | None
    created_at: str
    updated_at: str


class Message(_MessageRequired, total=False):
    cancel_if_replied: bool
    archive: SendArchiveStatus


class HeldMessage(TypedDict):
    """Returned with HTTP 202 instead of a Message when the API key holds email to outside
    addresses for review and a recipient is outside the organization's own domains. Nothing was
    sent: the email was saved as a draft in the sending mailbox, and a person reviews and sends it
    from Shipmail."""

    object: Literal["held_message"]
    status: Literal["held_for_review"]
    # The draft the email was saved as, in the sending mailbox.
    draft_id: str
    mailbox_id: str
    # The To, Cc and Bcc addresses outside the organization's own domains.
    external_recipients: list[str]
    # The client_reference the send named. It is kept with the draft, with metadata and
    # track_reply, and applied to the message a person sends from it.
    client_reference: str | None
    # The POST /messages/batch request this hold came from, or None.
    batch_id: str | None


class MessageBatchItemError(TypedDict):
    """A batch item that was refused. The other items of the batch were still processed."""

    object: Literal["error"]
    # The item's position in the request's messages list.
    index: int
    # The HTTP status this item alone would have had.
    status: int
    error: ApiErrorInfo


MessageBatchItem = Union[Message, HeldMessage, MessageBatchItemError]


class MessageBatch(TypedDict):
    object: Literal["message_batch"]
    batch_id: str
    # One result per item, in request order.
    data: list[MessageBatchItem]


class SendMessageBatchParams(TypedDict):
    # 1 to 50 messages, each a send body.
    messages: list[SendMessageParams]


def is_held_message(value: Message | HeldMessage | MessageBatchItemError) -> TypeGuard[HeldMessage]:
    """True when a send or reply was held for review as a draft instead of being sent."""
    return value.get("object") == "held_message"


def is_message_batch_item_error(value: MessageBatchItem) -> TypeGuard[MessageBatchItemError]:
    """True when a batch item was refused instead of being sent or held."""
    return value.get("object") == "error"


class _AttachmentRequired(TypedDict):
    filename: str
    content: str


class Attachment(_AttachmentRequired, total=False):
    content_type: str


class StagedAttachment(TypedDict):
    object: Literal["staged_attachment"]
    id: str
    mailbox_id: str
    filename: str
    content_type: str
    size: int
    sha256: str
    expires_at: str


class PrepareStagedAttachmentUploadParams(TypedDict):
    filename: str
    content_type: str
    size: int
    sha256: str


class StagedAttachmentUpload(TypedDict):
    object: Literal["staged_attachment_upload"]
    mailbox_id: str
    filename: str
    content_type: str
    size: int
    sha256: str
    upload_url: str
    expires_at: str


class OutboundHeader(TypedDict):
    name: str
    value: str


class _SendMessageRequired(TypedDict):
    to: list[EmailRecipientInput]


# "hello@example.com" or "Acme Support <hello@example.com>".
# For a transactional sender, pass the bare sender address. Shipmail adds its name, and its
# Reply-To unless you set reply_to.
_SendMessageFrom = TypedDict("_SendMessageFrom", {"from": str}, total=False)


class _VerificationCode(TypedDict):
    code: str
    origin: str


class SendMessageParams(_SendMessageRequired, _SendMessageFrom, total=False):
    mailbox_id: str
    subject: str
    cc: list[EmailRecipientInput]
    bcc: list[EmailRecipientInput]
    reply_to: EmailRecipientInput
    html: str
    text: str
    # A stored template. With it, omit subject, html and text.
    template: SendMessageTemplate
    # Adds OTP-Token and derives missing text from HTML. Include the same code in each body.
    verification_code: _VerificationCode
    in_reply_to: str
    references: list[str]
    # Base64 attachments, at most 20. The whole email can be up to 10 MB, attachments and encoding
    # included; a larger one is refused with 422. The only attachments a transactional sender takes.
    attachments: list[Attachment]
    staged_attachment_ids: list[str]
    client_reference: str
    metadata: dict[str, str | int | float | bool | None]
    source_rfc_message_id: str
    headers: list[OutboundHeader]
    scheduled_at: str
    cancel_if_replied: bool
    track_reply: bool
    add_signature: bool
    sandbox_outcome: SandboxOutcome


class _ScheduledMessageRequired(TypedDict):
    object: Literal["scheduled_message"]
    id: str
    scheduled_message_id: str
    kind: Literal["scheduled", "undo"]
    mailbox_id: str
    mailbox_address: str
    from_address: str
    identity_id: str
    mode: DataMode
    subject: str
    to: list[EmailRecipient]
    cc: list[EmailRecipient]
    bcc: list[EmailRecipient]
    attachments: list[AttachmentMetadata]
    scheduled_at: str
    created_at: str
    updated_at: str
    last_error: str | None


class ScheduledMessageUploadedAttachment(TypedDict):
    blob_id: str
    filename: str
    content_type: str
    size: int


class ScheduledMessage(_ScheduledMessageRequired, total=False):
    # "settling": a send attempt may already have gone out and is being checked; the message
    # cannot be updated or cancelled until that resolves. Absent from servers older than the field.
    status: Literal["scheduled", "settling", "cancelled"]
    cancel_if_replied: bool
    cancel_reason: Literal["recipient_replied"] | None
    draft_email_id: str
    from_name: str
    text: str
    html: str
    in_reply_to: str | None
    references: list[str]
    uploaded_attachments: list[ScheduledMessageUploadedAttachment]


class ScheduledMessageList(TypedDict):
    object: Literal["scheduled_message_list"]
    data: list[ScheduledMessage]
    total: int


class ListScheduledMessagesParams(TypedDict, total=False):
    include_held: bool
    include_cancelled: bool
    search: str
    limit: int


class _UpdateScheduledMessageRequired(TypedDict):
    to: list[EmailRecipientInput]
    subject: str
    scheduled_at: str


class _ScheduledReplyCancellationParams(TypedDict):
    cancel_if_replied: bool


class _ReplaceScheduledMessageParams(_UpdateScheduledMessageRequired, total=False):
    cancel_if_replied: bool
    cc: list[EmailRecipientInput]
    bcc: list[EmailRecipientInput]
    html: str
    text: str
    in_reply_to: str
    references: list[str]
    staged_attachment_ids: list[str]


UpdateScheduledMessageParams = _ReplaceScheduledMessageParams | _ScheduledReplyCancellationParams


class ListMessagesParams(PaginationParams, total=False):
    """One of mailbox_id, client_reference or batch_id is required."""

    mailbox_id: str
    client_reference: str
    # Messages sent by one POST /messages/batch request.
    batch_id: str


class MessageAnalytics(TypedDict):
    object: Literal["message_analytics"]
    id: str
    mailbox_id: str
    thread_id: str | None
    conversation_id: str | None
    client_reference: str | None
    direction: Literal["inbound", "outbound"]
    contact_addresses: list[str]
    recipient_count: int
    attachment_count: int
    source: MessageSource
    mode: DataMode
    status: MessageStatus
    scheduled_at: str | None
    created_at: str
    updated_at: str


class ListMessageAnalyticsParams(PaginationParams, total=False):
    updated_after: str
    updated_before: str


class MessageAnalyticsPagination(TypedDict):
    next_cursor: str | None
    has_more: bool
    limit: int
    snapshot_at: str


class MessageAnalyticsPage(TypedDict):
    data: list[MessageAnalytics]
    pagination: MessageAnalyticsPagination


class _ReplyToMessageRequired(TypedDict):
    to: list[EmailRecipientInput]


class ReplyToMessageParams(_ReplyToMessageRequired, total=False):
    archive: bool
    attachments: list[Attachment]
    staged_attachment_ids: list[str]
    html: str
    text: str
    cc: list[EmailRecipientInput]
    bcc: list[EmailRecipientInput]
    client_reference: str
    metadata: dict[str, str | int | float | bool | None]
    source_rfc_message_id: str
    headers: list[OutboundHeader]
    scheduled_at: str
    cancel_if_replied: bool
    track_reply: bool
    add_signature: bool
    sandbox_outcome: SandboxOutcome


class _InjectSandboxInboundRequired(TypedDict):
    from_: EmailRecipientInput
    subject: str


class InjectSandboxInboundParams(_InjectSandboxInboundRequired, total=False):
    to: list[EmailRecipientInput]
    cc: list[EmailRecipientInput]
    text: str
    html: str
    message_id: str
    in_reply_to: str
    references: list[str]
    received_at: str
    headers: list[OutboundHeader]


CalendarInvitationResponse = Literal["accepted", "tentative", "declined"]


class RespondToInvitationParams(TypedDict):
    response: CalendarInvitationResponse


class CalendarInvitationResponseResult(TypedDict):
    object: Literal["invitation_response"]
    message_id: str
    response: CalendarInvitationResponse
    replied: bool
    calendar_event_id: str | None
