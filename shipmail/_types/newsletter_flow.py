from __future__ import annotations

from typing import Literal, TypedDict, Union

from .newsletter import NewsletterBlock, NewsletterStylingMode
from .segment import SegmentRule

NewsletterFlowStatus = Literal["on", "off"]
NewsletterFlowTemplate = Literal["empty", "welcome_series", "lead_magnet"]
NewsletterFlowRunState = Literal["waiting", "sending", "finished", "stopped"]
NewsletterFlowStopReason = Literal["not_eligible", "flow_deleted", "stopped_by_api"]
NewsletterFlowStartStatus = Literal["started", "already_ran", "not_eligible", "not_found", "refused_by_key"]
NewsletterFlowEventKind = Literal["entered", "sent", "skipped", "yes", "no", "finished", "stopped"]


class NewsletterFlowHrefMatch(TypedDict):
    match: Literal["exact", "prefix"]
    value: str


class _NewsletterFlowSubscribedTriggerRequired(TypedDict):
    kind: Literal["subscribed"]


class _NewsletterFlowSubscribedTrigger(_NewsletterFlowSubscribedTriggerRequired, total=False):
    source: str | None
    """Only readers who sign up with this source start the flow. Absent or None: every signup."""


class _NewsletterFlowApiTrigger(TypedDict):
    kind: Literal["api"]


class _NewsletterFlowLinkTrigger(TypedDict):
    kind: Literal["link_clicked"]
    newsletterId: str | None
    href: NewsletterFlowHrefMatch


NewsletterFlowTrigger = Union[
    _NewsletterFlowSubscribedTrigger, _NewsletterFlowApiTrigger, _NewsletterFlowLinkTrigger
]


class _NewsletterFlowClickedConditionRequired(TypedDict):
    kind: Literal["clicked"]
    stepId: str | None
    """An email step above the condition, or None for any email of the flow, removed ones included."""


class _NewsletterFlowClickedCondition(_NewsletterFlowClickedConditionRequired, total=False):
    href: NewsletterFlowHrefMatch


class _NewsletterFlowOpenedCondition(TypedDict):
    kind: Literal["opened"]
    stepId: str | None
    """An email step above the condition, or None for any email of the flow, removed ones included."""


class _NewsletterFlowSegmentCondition(TypedDict):
    kind: Literal["in_segment"]
    segmentId: str


class _NewsletterFlowRuleCondition(TypedDict):
    kind: Literal["rule"]
    rule: SegmentRule


NewsletterFlowCondition = Union[
    _NewsletterFlowClickedCondition,
    _NewsletterFlowOpenedCondition,
    _NewsletterFlowSegmentCondition,
    _NewsletterFlowRuleCondition,
]


class _NewsletterFlowEmailStep(TypedDict):
    kind: Literal["email"]
    newsletterId: str
    next: str | None


# "from" is a Python keyword, so the optional field is declared with the functional syntax.
_NewsletterFlowWaitFrom = TypedDict(
    "_NewsletterFlowWaitFrom", {"from": Literal["arrival", "last_email"]}, total=False,
)


class _NewsletterFlowWaitStep(_NewsletterFlowWaitFrom):
    kind: Literal["wait"]
    minutes: int
    next: str | None


class _NewsletterFlowConditionStepThen(TypedDict, total=False):
    then: str | None


class _NewsletterFlowConditionStep(_NewsletterFlowConditionStepThen):
    kind: Literal["condition"]
    condition: NewsletterFlowCondition
    yes: str | None
    no: str | None


class _NewsletterFlowSetFieldStep(TypedDict):
    kind: Literal["set_field"]
    key: str
    value: str | None
    next: str | None


class _NewsletterFlowExitStep(TypedDict):
    kind: Literal["exit"]


NewsletterFlowStep = Union[
    _NewsletterFlowEmailStep,
    _NewsletterFlowWaitStep,
    _NewsletterFlowConditionStep,
    _NewsletterFlowSetFieldStep,
    _NewsletterFlowExitStep,
]


class NewsletterFlowGraph(TypedDict):
    trigger: NewsletterFlowTrigger
    first: str | None
    steps: dict[str, NewsletterFlowStep]


class NewsletterFlow(TypedDict):
    id: str
    object: Literal["newsletter_flow"]
    audience_id: str
    name: str
    status: NewsletterFlowStatus
    current_version_id: str | None
    paused_at: str | None
    pause_reason: str | None
    created_at: str


class NewsletterFlowVersion(TypedDict):
    id: str
    number: int
    graph: NewsletterFlowGraph
    revision: int
    published_at: str | None
    updated_at: str


class NewsletterFlowDetail(NewsletterFlow):
    current: NewsletterFlowVersion | None
    draft: NewsletterFlowVersion | None
    email_updated_at: dict[str, str]


class NewsletterFlowEmail(TypedDict):
    newsletter_id: str
    updated_at: str


class NewsletterFlowRun(TypedDict):
    id: str
    version_id: str
    subscriber_id: str
    email_address: str | None
    step_id: str | None
    state: NewsletterFlowRunState
    due_at: str
    started_at: str
    finished_at: str | None
    stop_reason: NewsletterFlowStopReason | None


class NewsletterFlowStepEventCount(TypedDict):
    step_id: str | None
    kind: NewsletterFlowEventKind
    count: int


class NewsletterFlowActiveStepCount(TypedDict):
    version_id: str
    step_id: str | None
    count: int


class NewsletterFlowStats(TypedDict):
    version_id: str
    events: list[NewsletterFlowStepEventCount]
    active: list[NewsletterFlowActiveStepCount]


class NewsletterFlowStartResult(TypedDict):
    subscriber_id: str
    status: NewsletterFlowStartStatus


class ListNewsletterFlowsResponse(TypedDict):
    data: list[NewsletterFlow]


class ListNewsletterFlowRunsResponse(TypedDict):
    data: list[NewsletterFlowRun]


class StartNewsletterFlowRunsResponse(TypedDict):
    data: list[NewsletterFlowStartResult]


class PublishNewsletterFlowResponse(TypedDict):
    version: NewsletterFlowVersion
    moved_runs: int


class ListNewsletterFlowsParams(TypedDict, total=False):
    audience_id: str


class _CreateNewsletterFlowRequired(TypedDict):
    audience_id: str
    name: str


class CreateNewsletterFlowParams(_CreateNewsletterFlowRequired, total=False):
    template: NewsletterFlowTemplate


class UpdateNewsletterFlowParams(TypedDict, total=False):
    name: str
    status: NewsletterFlowStatus


class SaveNewsletterFlowDraftParams(TypedDict):
    revision: int
    graph: NewsletterFlowGraph


class _PublishNewsletterFlowRequired(TypedDict):
    revision: int


class PublishNewsletterFlowParams(_PublishNewsletterFlowRequired, total=False):
    email_updated_at: dict[str, str]
    # Moving runs can return conversion_in_progress while legacy readers await conversion.
    move_runs: bool


class SaveNewsletterFlowEmailParams(TypedDict, total=False):
    subject: str
    preview_text: str | None
    blocks: list[NewsletterBlock]
    content_markdown: str
    sender_identity_id: str
    track_engagement: bool
    add_utm_tags: bool
    styling_mode: NewsletterStylingMode


class GetNewsletterFlowStatsParams(TypedDict, total=False):
    version_id: str


class ListNewsletterFlowRunsParams(TypedDict, total=False):
    state: NewsletterFlowRunState
    subscriber_id: str
    limit: int


class StartNewsletterFlowRunsParams(TypedDict):
    subscriber_ids: list[str]
