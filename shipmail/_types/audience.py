from __future__ import annotations

from typing import Literal, TypedDict, Union

from .common import PaginationParams
from .newsletter import NewsletterPublishTarget
from .suppression import SuppressionReason

SubscriberStatus = Literal[
    "subscribed",
    "pending",
    "unsubscribed",
    "bounced",
    "complained",
    "suppressed",
    "transactional_only",
    "dormant",
]
SubscriberOutcome = Literal[
    "created",
    "updated",
    "skipped_not_mailable",
    "skipped_invalid",
    "skipped_cap",
    "skipped_quota",
]

# Why an add skipped an address as not mailable. "not_resubscribable_status" means the member is
# unsubscribed, bounced or complained in this audience; only resubscribe changes that.
SubscriberSkipReason = Literal[
    "unsubscribed",
    "complaint",
    "hard_bounce",
    "soft_bounce",
    "manual",
    "not_resubscribable_status",
]

# Why an add refused an address as invalid. "duplicate": the address appears earlier in the same
# request. "typo": a likely misspelled domain; suggestion holds the corrected address.
# "undeliverable": Shipmail will not send to the address.
SubscriberInvalidReason = Literal[
    "malformed",
    "duplicate",
    "role_address",
    "test_address",
    "disposable_domain",
    "typo",
    "spam_trap",
    "no_mail_domain",
    "undeliverable",
]

MergeFields = dict[str, str | int | float | bool | None]


class EmailCopyEntry(TypedDict):
    """One language's wording: a one-line subject (at most 120 characters) and a plain-text
    message (at most 600)."""

    subject: str
    message: str


class EmailCopy(TypedDict, total=False):
    """An audience's own wording for one of its emails, per language. Only the subject and the
    opening message change; the button, links, expiry, unsubscribe link and sender details stay
    fixed. A language left out, and a reader whose email is in another language, get the built-in
    email. Text may hold no links or domain names, email addresses, phone numbers or invisible
    characters."""

    en: EmailCopyEntry
    fr: EmailCopyEntry
    es: EmailCopyEntry


class Audience(TypedDict):
    object: Literal["audience"]
    id: str
    name: str
    description: str | None
    member_count: int
    subscribed_count: int
    consent_source: str | None
    feed_enabled: bool
    feed_url: str | None
    # Whether new issues for this audience start with a View in browser link.
    view_in_browser_default: bool
    # Whether a new newsletter tracks opens and clicks when its creator omits track_engagement.
    track_engagement_default: bool
    # Where new issues created in the dashboard go. Needs the website or feed on, or it is email.
    publish_target_default: NewsletterPublishTarget
    # Whether new issues created in the dashboard add UTM tags to their links.
    add_utm_tags_default: bool
    # The feed title link new issues created in the dashboard start with, or None for none.
    feed_entry_url_default: str | None
    cleanup_enabled: bool
    cleanup_ignored_issues: int
    cleanup_inactive_days: int
    # Whether a cold subscriber gets the last-chance email first, or turns dormant with no email.
    cleanup_send_last_chance: bool
    confirmation_email_copy: EmailCopy | None
    last_chance_email_copy: EmailCopy | None
    created_at: str
    updated_at: str


class AudienceFeed(TypedDict):
    object: Literal["audience_feed"]
    audience_id: str
    enabled: bool
    title: str | None
    subtitle: str | None
    site_url: str | None
    canonical_url: str | None
    author_name: str | None
    icon_url: str | None
    entry_limit: int | None
    url: str | None
    updated_at: str


class OptoutNotMailableReason(TypedDict):
    """The reader unsubscribed from the organization's newsletters. Only a resubscribe lifts it."""

    reason: Literal["unsubscribed"]
    source: Literal["newsletter_optout"]
    created_at: str
    # The issue the reader unsubscribed from, when known.
    newsletter_id: str | None
    # True when the opt-out came from a test send.
    test_send: bool


class SuppressionNotMailableReason(TypedDict):
    """An address-health suppression (bounce, complaint or manual block)."""

    reason: SuppressionReason
    source: Literal["suppression"]
    created_at: str
    # None when the suppression is permanent.
    expires_at: str | None


# Tell them apart by "source".
NotMailableReason = Union[OptoutNotMailableReason, SuppressionNotMailableReason]


class Subscriber(TypedDict):
    object: Literal["subscriber"]
    id: str
    audience_id: str
    email_address: str
    display_name: str | None
    # Per audience.
    status: SubscriberStatus
    # Whether the organization may send newsletters to the address now. False when an
    # organization-wide opt-out or suppression blocks it, whatever the status in this audience.
    mailable: bool
    # What blocks the address, most decisive first. Empty when mailable.
    not_mailable_reasons: list[NotMailableReason]
    merge_fields: MergeFields
    consent_source: str | None
    # The reader's signup source, such as "checklist", or None.
    signup_source: str | None
    created_at: str
    updated_at: str


class _CreateAudienceParamsRequired(TypedDict):
    name: str
    consent_source: str


class CreateAudienceParams(_CreateAudienceParamsRequired, total=False):
    description: str | None


class UpdateAudienceParams(TypedDict, total=False):
    name: str
    description: str | None
    view_in_browser_default: bool
    track_engagement_default: bool
    # The starting Publish to, UTM tags and feed title link of issues created in the dashboard.
    # Existing issues keep their own values. None clears the feed title link.
    publish_target_default: NewsletterPublishTarget
    add_utm_tags_default: bool
    feed_entry_url_default: str | None
    cleanup_enabled: bool
    cleanup_ignored_issues: int
    cleanup_inactive_days: int
    cleanup_send_last_chance: bool
    # Replaces that email's wording; None or {} clears it. Adding or changing text needs a paid
    # plan and newsletter sending in good standing (403 otherwise).
    confirmation_email_copy: EmailCopy | None
    last_chance_email_copy: EmailCopy | None


class UpdateAudienceFeedParams(TypedDict, total=False):
    enabled: bool
    title: str | None
    subtitle: str | None
    site_url: str | None
    canonical_url: str | None
    author_name: str | None
    icon_url: str | None
    entry_limit: int | None


ListAudiencesParams = PaginationParams


class _AddSubscriberParamsRequired(TypedDict):
    email_address: str


class AddSubscriberParams(_AddSubscriberParamsRequired, total=False):
    display_name: str | None
    merge_fields: MergeFields
    consent_source: str | None
    consent_ip: str | None
    # A signup source such as "checklist": starts the live flows triggered by this source.
    signup_source: str | None


class _AddSubscribersBatchParamsRequired(TypedDict):
    subscribers: list[AddSubscriberParams]


class AddSubscribersBatchParams(_AddSubscribersBatchParamsRequired, total=False):
    # Check the list without adding anyone: each row gets the outcome it would have, and nothing is
    # written, charged or sent. It does not check the subscriber cap, the monthly add quota or the
    # API key's welcome-recipient permission.
    dry_run: bool


class UpdateSubscriberParams(TypedDict, total=False):
    display_name: str | None
    merge_fields: MergeFields


# "organization" (the default): no newsletter of the organization reaches the address again.
# "audience": the subscriber leaves this audience only, as an issue's unsubscribe link does.
UnsubscribeScope = Literal["organization", "audience"]


class UnsubscribeSubscriberParams(TypedDict, total=False):
    scope: UnsubscribeScope


class ResubscribeSubscriberParams(TypedDict):
    consent_source: str


class ResendSubscriberConfirmationParams(TypedDict, total=False):
    subscriber_ids: list[str]


class ConfirmationResendSkipped(TypedDict):
    not_found: int
    not_pending: int
    too_old: int
    resend_limit: int
    recently_sent: int


class ConfirmationResend(TypedDict):
    object: Literal["confirmation_resend"]
    audience_id: str
    sent: int
    failed: int
    skipped: ConfirmationResendSkipped
    remaining: int


class _SubscriberResultRequired(TypedDict):
    email_address: str
    outcome: SubscriberOutcome


class SubscriberResult(_SubscriberResultRequired, total=False):
    # A SubscriberSkipReason when outcome is "skipped_not_mailable", a SubscriberInvalidReason when
    # it is "skipped_invalid", otherwise absent.
    reason: SubscriberSkipReason | SubscriberInvalidReason
    # Present only when outcome is "skipped_invalid": the corrected address for a typo, else None.
    suggestion: str | None


class _AddSubscribersBatchResultRequired(TypedDict):
    results: list[SubscriberResult]


class AddSubscribersBatchResult(_AddSubscribersBatchResultRequired, total=False):
    # Present and True only for a dry run.
    dry_run: Literal[True]


class ListSubscribersParams(PaginationParams, total=False):
    status: SubscriberStatus
    email: str
