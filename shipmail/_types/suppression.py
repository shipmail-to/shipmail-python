from __future__ import annotations

from typing import List, Literal, Optional, TypedDict, Union

from .common import PaginationParams

SuppressionReason = Literal["hard_bounce", "complaint", "manual", "soft_bounce"]
# The reasons the list shows: a suppression's own, or "unsubscribe" for a newsletter opt-out.
SuppressionEntryReason = Literal["hard_bounce", "complaint", "manual", "soft_bounce", "unsubscribe"]
# "suppression" is address health (bounces, complaints, manual blocks), which remove() lifts.
# "newsletter_optout" is the reader's own unsubscribe, which only a resubscribe lifts.
SuppressionSource = Literal["suppression", "newsletter_optout"]
# "all" blocks every send, though email a person writes from a mailbox ignores a "soft_bounce"
# entry. The others come from a complaint and block one kind of email:
# "marketing" newsletters, "transactional" application senders, "mailbox" mail from a mailbox.
SuppressionScope = Literal["all", "marketing", "transactional", "mailbox"]
# The scopes an entry you add can have.
CreateSuppressionScope = Literal["all", "marketing"]


class Suppression(TypedDict):
    object: Literal["suppression"]
    email_address: str
    reason: SuppressionReason
    scope: SuppressionScope
    # None when the entry is permanent.
    expires_at: Optional[str]
    # True while a soft-bounce pause holds automated mail to the address, either the entry itself
    # (reason soft_bounce) or a pause held beside another block. Mail a person writes is never paused.
    paused: bool
    # When the pause ends; None when it is permanent or there is none.
    paused_until: Optional[str]
    created_at: str
    source: Literal["suppression"]


class NewsletterOptoutSuppression(TypedDict):
    """A newsletter opt-out as the suppression list shows it. It blocks newsletters only."""

    object: Literal["suppression"]
    email_address: str
    reason: Literal["unsubscribe"]
    scope: Literal["marketing"]
    expires_at: None
    paused: Literal[False]
    paused_until: None
    created_at: str
    source: Literal["newsletter_optout"]
    # The issue the reader unsubscribed from, when known.
    newsletter_id: Optional[str]
    # True when the opt-out came from a test send.
    test_send: bool


# One item of suppressions.list(): tell them apart by "source".
SuppressionEntry = Union[Suppression, NewsletterOptoutSuppression]


class SuppressionRemoval(TypedDict):
    """remove() removed the suppression, but the address keeps its newsletter opt-out."""

    object: Literal["suppression_removal"]
    email_address: str
    removed: Literal[True]
    newsletter_optout_remains: Literal[True]
    message: str


class RemoveSuppressionsBatchParams(TypedDict):
    # 1 to 500 addresses. Each is trimmed and lowercased; duplicates are collapsed.
    emails: List[str]


# "skipped_consent_opt_out": the address only has a newsletter opt-out, which is never removed.
# "failed": an unexpected error on that one address; the others still ran, so retry it.
SuppressionRemovalOutcome = Literal["removed", "not_found", "skipped_consent_opt_out", "failed"]


class SuppressionRemovalResult(TypedDict):
    email_address: str
    outcome: SuppressionRemovalOutcome
    # True when a newsletter opt-out still blocks newsletters to the address.
    newsletter_optout_remains: bool


class RemoveSuppressionsBatchResult(TypedDict):
    """remove_batch(): one result per distinct address, in input order."""

    results: List[SuppressionRemovalResult]


class ResubscribeNewsletterOptoutParams(TypedDict):
    # Where and how the reader opted in again.
    consent_source: str


class NewsletterOptoutLift(TypedDict):
    """resubscribe() lifted the address's newsletter opt-out with fresh consent."""

    object: Literal["newsletter_opt_out_lift"]
    email_address: str
    consent_source: str
    consent_attested_at: str
    # When the lifted opt-out was recorded.
    opted_out_at: str
    # The newsletter the reader had unsubscribed from, when known.
    newsletter_id: Optional[str]


class ListSuppressionsParams(PaginationParams, total=False):
    scope: SuppressionScope
    reason: SuppressionEntryReason
    # One exact address. A key limited to some mailboxes, domains or audiences must pass it.
    email: str


class _CreateSuppressionParamsRequired(TypedDict):
    email: str


class CreateSuppressionParams(_CreateSuppressionParamsRequired, total=False):
    # Defaults to "all".
    scope: CreateSuppressionScope
