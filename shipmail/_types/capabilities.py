from __future__ import annotations

from typing import Literal, TypedDict

ApiKeyScope = Literal[
    "*",
    "audiences:read",
    "audiences:write",
    "automations:read",
    "automations:write",
    "booking_pages:read",
    "booking_pages:write",
    "booking_settings:read",
    "booking_settings:write",
    "calendar:read",
    "calendar:write",
    "customers:read",
    "customers:write",
    "domains:read",
    "domains:write",
    "files:read",
    "files:write",
    "mailboxes:read",
    "mailboxes:export",
    "mailboxes:write",
    "mailbox_credentials:read",
    "mailbox_credentials:write",
    "mailbox_forwarding:read",
    "mailbox_forwarding:write",
    "mailbox_rules:read",
    "mailbox_rules:write",
    "members:read",
    "members:write",
    "organization:read",
    "organization:write",
    "messages:read",
    "messages:review",
    "messages:write",
    "messages:delete",
    "drafts:write",
    "drafts:compose",
    "drafts:send",
    "messages:send",
    "newsletters:read",
    "newsletters:write",
    "newsletters:draft",
    "threads:read",
    "webhooks:read",
    "webhooks:write",
    "suppressions:read",
    "suppressions:write",
    "templates:read",
    "templates:write",
]


class CapabilityResourceConstraints(TypedDict):
    mailbox_ids: list[str] | None
    domain_ids: list[str] | None
    audience_ids: list[str] | None
    resource_semantics: Literal["legacy-intersection", "union-v2"]
    # True when the key holds email to outside addresses for review: a send or reply to an
    # address outside the organization's own domains is saved as a draft instead of being sent.
    hold_external_sends: bool


class CapabilityOrganizationAi(TypedDict):
    models_enabled: bool
    automatic_send_enabled: bool


class CapabilityOrganization(TypedDict):
    # IANA zone used when a request and the credential's user name none, or None.
    default_timezone: str | None
    # Whether AI models and automatic sending are in effect for the organization now.
    ai: CapabilityOrganizationAi


class CapabilityAliases(TypedDict):
    # Aliases the organization has now, on every mailbox.
    used: int
    # The most the plan allows, or None when unlimited.
    limit: int | None


class CapabilityUsage(TypedDict):
    # How many the organization has now.
    used: int
    # The most the plan allows, or None when unlimited.
    limit: int | None


class CapabilityPeriodUsage(TypedDict):
    # How many the organization used in this period.
    used: int
    # The most the plan allows, or None when unlimited.
    limit: int | None
    # When the count resets, as an ISO 8601 timestamp.
    resets_at: str


class CapabilityDailyRecipients(CapabilityPeriodUsage):
    # True while Shipmail throttles the organization's sending. limit is then
    # already the throttled, halved limit.
    throttled: bool


class CapabilityLimits(TypedDict):
    # Mailboxes the organization has now.
    mailboxes: CapabilityUsage
    # Messages sent this UTC calendar month. Resets at the start of the next one.
    monthly_sends: CapabilityPeriodUsage
    # Recipients sent to today. Resets at 00:00 UTC.
    daily_recipients: CapabilityDailyRecipients


class CapabilitiesResponse(TypedDict):
    capability_version: str
    scopes: list[ApiKeyScope]
    constraints: CapabilityResourceConstraints
    allowed_mcp_tools: list[str]
    aliases: CapabilityAliases
    organization: CapabilityOrganization
    # How much of the plan's mailbox, monthly send and daily recipient limits is
    # used.
    limits: CapabilityLimits
