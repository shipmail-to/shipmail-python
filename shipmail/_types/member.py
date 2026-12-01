from __future__ import annotations

from typing import Literal, TypedDict

from .common import PaginationParams

MemberRole = Literal["owner", "admin", "member"]
MemberMailboxAccessScope = Literal["all", "selected"]


class MemberMailboxAccess(TypedDict):
    scope: MemberMailboxAccessScope
    # Empty for `all`. For `selected`, API-key responses may include only IDs the key can reach.
    mailbox_ids: list[str]


class Member(TypedDict):
    object: Literal["member"]
    id: str
    email: str
    name: str
    role: MemberRole
    mailbox_access: MemberMailboxAccess
    # A Manage only Owner or Admin sets up domains, mailboxes and settings, cannot read mail, and
    # holds no seat.
    manage_only: bool
    created_at: str


class SetMemberManageOnlyParams(TypedDict):
    # `True` switches to Manage only; `False` restores mail access, which takes a seat.
    manage_only: bool


ListMembersParams = PaginationParams

InvitationRole = Literal["admin", "member"]
MemberInvitationErrorCode = Literal["invite_no_mailbox"]


class _InvitationClaim(TypedDict):
    email: str
    claimed_at: str


class Invitation(TypedDict):
    object: Literal["invitation"]
    status: Literal["pending", "awaiting_approval", "expired"]
    claim: _InvitationClaim | None
    id: str
    email: str
    role: InvitationRole
    mailbox_access: MemberMailboxAccess
    # Only a `member` can carry `editor`.
    newsletter_role: Literal["editor"] | None
    # An Admin invited as Manage only joins without mail access and holds no seat.
    manage_only: bool
    created_at: str
    expires_at: str | None


class InvitationList(TypedDict):
    data: list[Invitation]


class _InviteMemberParamsRequired(TypedDict):
    email: str
    role: InvitationRole


class InviteMemberParams(_InviteMemberParamsRequired, total=False):
    # Defaults to `selected`. `mailbox_ids` is ignored for `all`.
    mailbox_access: MemberMailboxAccessScope
    mailbox_ids: list[str]
    newsletter_role: Literal["editor"] | None
    # Invite an Admin as Manage only: `role` `admin`, `selected` access, no mailboxes, no newsletter
    # role. Needs no free seat.
    manage_only: bool
