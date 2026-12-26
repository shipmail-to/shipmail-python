from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import quote

from .._base_client import RequestOptions
from .._pagination import AsyncPage, SyncPage, _pagination_query

if TYPE_CHECKING:
    from .._client import AsyncShipmail, Shipmail
    from .._types.audience import (
        AddSubscriberParams,
        AddSubscribersBatchParams,
        AddSubscribersBatchResult,
        Audience,
        AudienceFeed,
        ConfirmationResend,
        CreateAudienceParams,
        ListAudiencesParams,
        ListSubscribersParams,
        ResendSubscriberConfirmationParams,
        ResubscribeSubscriberParams,
        Subscriber,
        SubscriberResult,
        UnsubscribeSubscriberParams,
        UpdateAudienceFeedParams,
        UpdateAudienceParams,
        UpdateSubscriberParams,
    )
    from .._types.common import MethodOptions, PaginatedResponse
    from .._types.newsletter_design import NewsletterDesign, NewsletterDesignState, PublishAudienceDesignBody
    from .._types.newsletter_website import (
        CreateNewsletterAuthorParams,
        ListNewsletterAuthorsResponse,
        NewsletterAuthor,
        NewsletterDesignPreview,
        NewsletterWebsite,
        NewsletterWebsitePreview,
        PreviewAudienceDesignParams,
        PreviewNewsletterWebsiteParams,
        SetNewsletterWebsiteDomainParams,
        UpdateNewsletterAuthorParams,
        UpdateNewsletterWebsiteParams,
    )
    from .._types.segment import (
        CreateSegmentParams,
        ListSegmentsResponse,
        Segment,
        UpdateSegmentParams,
    )
    from .._types.welcome_sequence import (
        CreateWelcomeStepParams,
        DeletedWelcomeStep,
        UpdateWelcomeSequenceParams,
        UpdateWelcomeStepParams,
        WelcomeSequence,
        WelcomeStep,
    )


def _subs(audience_id: str) -> str:
    return f"/audiences/{quote(audience_id, safe='')}/subscribers"


def _feed(audience_id: str) -> str:
    return f"/audiences/{quote(audience_id, safe='')}/feed"


def _welcome(audience_id: str) -> str:
    return f"/audiences/{quote(audience_id, safe='')}/welcome-sequence"


def _welcome_step(audience_id: str, step_id: str) -> str:
    return f"{_welcome(audience_id)}/steps/{quote(step_id, safe='')}"


def _segments(audience_id: str) -> str:
    return f"/audiences/{quote(audience_id, safe='')}/segments"


def _segment(audience_id: str, segment_id: str) -> str:
    return f"{_segments(audience_id)}/{quote(segment_id, safe='')}"


def _website(audience_id: str) -> str:
    return f"/audiences/{quote(audience_id, safe='')}/website"


def _authors(audience_id: str) -> str:
    return f"/audiences/{quote(audience_id, safe='')}/authors"


def _author(audience_id: str, author_id: str) -> str:
    return f"{_authors(audience_id)}/{quote(author_id, safe='')}"


def _member(audience_id: str, subscriber_id: str) -> str:
    return f"{_subs(audience_id)}/{quote(subscriber_id, safe='')}"


class SyncSubscribers:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def add(
        self, audience_id: str, params: AddSubscriberParams, options: MethodOptions | None = None
    ) -> SubscriberResult:
        return self._client.request(
            RequestOptions(method="POST", path=_subs(audience_id), body=params, method_options=options)
        )

    def add_batch(
        self, audience_id: str, params: AddSubscribersBatchParams, options: MethodOptions | None = None
    ) -> AddSubscribersBatchResult:
        return self._client.request(
            RequestOptions(method="POST", path=f"{_subs(audience_id)}/batch", body=params, method_options=options)
        )

    def list(
        self, audience_id: str, params: ListSubscribersParams | None = None, options: MethodOptions | None = None
    ) -> PaginatedResponse:
        return self._client.request(
            RequestOptions(
                method="GET",
                path=_subs(audience_id),
                query={
                    "cursor": params.get("cursor") if params else None,
                    "limit": params.get("limit") if params else None,
                    "status": params.get("status") if params else None,
                    "email": params.get("email") if params else None,
                },
                method_options=options,
            )
        )

    def list_auto_paginating(
        self, audience_id: str, *, limit: int | None = None, status: str | None = None, email: str | None = None
    ) -> SyncPage[Subscriber]:
        return SyncPage(self._client, _subs(audience_id), {"limit": limit, "status": status, "email": email})

    def get(self, audience_id: str, subscriber_id: str, options: MethodOptions | None = None) -> Subscriber:
        return self._client.request(
            RequestOptions(method="GET", path=_member(audience_id, subscriber_id), method_options=options)
        )

    def get_by_email(self, audience_id: str, email: str, options: MethodOptions | None = None) -> Subscriber:
        return self._client.request(
            RequestOptions(
                method="GET", path=f"{_subs(audience_id)}/by-email/{quote(email, safe='')}", method_options=options
            )
        )

    def update(
        self, audience_id: str, subscriber_id: str, params: UpdateSubscriberParams, options: MethodOptions | None = None
    ) -> Subscriber:
        return self._client.request(
            RequestOptions(
                method="PATCH", path=_member(audience_id, subscriber_id), body=params, method_options=options
            )
        )

    def unsubscribe(
        self,
        audience_id: str,
        subscriber_id: str,
        params: UnsubscribeSubscriberParams | None = None,
        options: MethodOptions | None = None,
    ) -> Subscriber:
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_member(audience_id, subscriber_id)}/unsubscribe",
                body=params,
                method_options=options,
            )
        )

    def resubscribe(
        self,
        audience_id: str,
        subscriber_id: str,
        params: ResubscribeSubscriberParams,
        options: MethodOptions | None = None,
    ) -> Subscriber:
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_member(audience_id, subscriber_id)}/resubscribe",
                body=params,
                method_options=options,
            )
        )

    def resend_confirmation(
        self,
        audience_id: str,
        params: ResendSubscriberConfirmationParams | None = None,
        options: MethodOptions | None = None,
    ) -> ConfirmationResend:
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_subs(audience_id)}/resend-confirmation",
                body=params or {},
                method_options=options,
            )
        )

    def remove(self, audience_id: str, subscriber_id: str, options: MethodOptions | None = None) -> None:
        self._client.request(
            RequestOptions(method="DELETE", path=_member(audience_id, subscriber_id), method_options=options)
        )


class SyncAudienceFeeds:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def get(self, audience_id: str, options: MethodOptions | None = None) -> AudienceFeed:
        return self._client.request(
            RequestOptions(method="GET", path=_feed(audience_id), method_options=options)
        )

    def update(
        self,
        audience_id: str,
        params: UpdateAudienceFeedParams,
        options: MethodOptions | None = None,
    ) -> AudienceFeed:
        return self._client.request(
            RequestOptions(
                method="PATCH",
                path=_feed(audience_id),
                body=params,
                method_options=options,
            )
        )

    def rotate(self, audience_id: str, options: MethodOptions | None = None) -> AudienceFeed:
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_feed(audience_id)}/rotate",
                method_options=options,
            )
        )

    def revoke(self, audience_id: str, options: MethodOptions | None = None) -> AudienceFeed:
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_feed(audience_id)}/revoke",
                method_options=options,
            )
        )


class SyncWelcomeSequences:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def get(self, audience_id: str, options: MethodOptions | None = None) -> WelcomeSequence:
        return self._client.request(
            RequestOptions(method="GET", path=_welcome(audience_id), method_options=options)
        )

    def update(
        self,
        audience_id: str,
        params: UpdateWelcomeSequenceParams,
        options: MethodOptions | None = None,
    ) -> WelcomeSequence:
        return self._client.request(
            RequestOptions(method="PATCH", path=_welcome(audience_id), body=params, method_options=options)
        )

    def create_step(
        self,
        audience_id: str,
        params: CreateWelcomeStepParams,
        options: MethodOptions | None = None,
    ) -> WelcomeStep:
        """Deprecated. Use the newsletter_flows resource."""
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_welcome(audience_id)}/steps",
                body=params,
                method_options=options,
            )
        )

    def update_step(
        self,
        audience_id: str,
        step_id: str,
        params: UpdateWelcomeStepParams,
        options: MethodOptions | None = None,
    ) -> WelcomeStep:
        """Deprecated. Use the newsletter_flows resource."""
        return self._client.request(
            RequestOptions(
                method="PATCH",
                path=_welcome_step(audience_id, step_id),
                body=params,
                method_options=options,
            )
        )

    def delete_step(
        self, audience_id: str, step_id: str, options: MethodOptions | None = None
    ) -> DeletedWelcomeStep:
        """Deprecated. Use the newsletter_flows resource."""
        return self._client.request(
            RequestOptions(method="DELETE", path=_welcome_step(audience_id, step_id), method_options=options)
        )


class SyncSegments:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def list(self, audience_id: str, options: MethodOptions | None = None) -> ListSegmentsResponse:
        return self._client.request(
            RequestOptions(method="GET", path=_segments(audience_id), method_options=options)
        )

    def create(
        self,
        audience_id: str,
        params: CreateSegmentParams,
        options: MethodOptions | None = None,
    ) -> Segment:
        return self._client.request(
            RequestOptions(method="POST", path=_segments(audience_id), body=params, method_options=options)
        )

    def get(self, audience_id: str, segment_id: str, options: MethodOptions | None = None) -> Segment:
        return self._client.request(
            RequestOptions(method="GET", path=_segment(audience_id, segment_id), method_options=options)
        )

    def update(
        self,
        audience_id: str,
        segment_id: str,
        params: UpdateSegmentParams,
        options: MethodOptions | None = None,
    ) -> Segment:
        return self._client.request(
            RequestOptions(
                method="PATCH",
                path=_segment(audience_id, segment_id),
                body=params,
                method_options=options,
            )
        )

    def delete(self, audience_id: str, segment_id: str, options: MethodOptions | None = None) -> None:
        self._client.request(
            RequestOptions(method="DELETE", path=_segment(audience_id, segment_id), method_options=options)
        )


class SyncAudienceWebsites:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def get(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        return self._client.request(
            RequestOptions(
                method="GET",
                path=_website(audience_id),
                method_options=options,
            )
        )

    def update(
        self, audience_id: str, params: UpdateNewsletterWebsiteParams, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        """Change only the fields sent. Readers of a published website see the change at once."""
        return self._client.request(
            RequestOptions(
                method="PATCH",
                path=_website(audience_id),
                body=params,
                method_options=options,
            )
        )

    def preview(
        self, audience_id: str, params: PreviewNewsletterWebsiteParams | None = None, options: MethodOptions | None = None
    ) -> NewsletterWebsitePreview:
        """Show a change on a page that opens for 1 hour, and save nothing."""
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_website(audience_id)}/preview",
                body=params or {},
                method_options=options,
            )
        )

    def publish(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_website(audience_id)}/publish",
                method_options=options,
            )
        )

    def unpublish(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_website(audience_id)}/unpublish",
                method_options=options,
            )
        )

    def set_domain(
        self, audience_id: str, params: SetNewsletterWebsiteDomainParams, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        """Serve the website on your own domain. The result lists the DNS records to add."""
        return self._client.request(
            RequestOptions(
                method="PUT",
                path=f"{_website(audience_id)}/domain",
                body=params,
                method_options=options,
            )
        )

    def remove_domain(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        return self._client.request(
            RequestOptions(
                method="DELETE",
                path=f"{_website(audience_id)}/domain",
                method_options=options,
            )
        )

    def check_domain(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        """Look up the DNS records now."""
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_website(audience_id)}/domain/check",
                method_options=options,
            )
        )


class SyncAudienceAuthors:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def list(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> ListNewsletterAuthorsResponse:
        return self._client.request(
            RequestOptions(
                method="GET",
                path=_authors(audience_id),
                method_options=options,
            )
        )

    def create(
        self, audience_id: str, params: CreateNewsletterAuthorParams, options: MethodOptions | None = None
    ) -> NewsletterAuthor:
        return self._client.request(
            RequestOptions(
                method="POST",
                path=_authors(audience_id),
                body=params,
                method_options=options,
            )
        )

    def update(
        self, audience_id: str, author_id: str, params: UpdateNewsletterAuthorParams, options: MethodOptions | None = None
    ) -> NewsletterAuthor:
        return self._client.request(
            RequestOptions(
                method="PATCH",
                path=_author(audience_id, author_id),
                body=params,
                method_options=options,
            )
        )

    def delete(
        self, audience_id: str, author_id: str, options: MethodOptions | None = None
    ) -> None:
        self._client.request(
            RequestOptions(
                method="DELETE",
                path=_author(audience_id, author_id),
                method_options=options,
            )
        )


class SyncAudiences:
    authors: SyncAudienceAuthors
    feeds: SyncAudienceFeeds
    segments: SyncSegments
    subscribers: SyncSubscribers
    website: SyncAudienceWebsites
    welcome_sequence: SyncWelcomeSequences

    def __init__(self, client: Shipmail) -> None:
        self._client = client
        self.authors = SyncAudienceAuthors(client)
        self.feeds = SyncAudienceFeeds(client)
        self.segments = SyncSegments(client)
        self.subscribers = SyncSubscribers(client)
        self.website = SyncAudienceWebsites(client)
        self.welcome_sequence = SyncWelcomeSequences(client)

    def create(self, params: CreateAudienceParams, options: MethodOptions | None = None) -> Audience:
        return self._client.request(
            RequestOptions(method="POST", path="/audiences", body=params, method_options=options)
        )

    def list(
        self, params: ListAudiencesParams | None = None, options: MethodOptions | None = None
    ) -> PaginatedResponse:
        return self._client.request(
            RequestOptions(
                method="GET",
                path="/audiences",
                query=_pagination_query(params),
                method_options=options,
            )
        )

    def list_auto_paginating(self, *, limit: int | None = None) -> SyncPage[Audience]:
        return SyncPage(self._client, "/audiences", {"limit": limit})

    def get_design(self, id: str, options: MethodOptions | None = None) -> NewsletterDesignState:
        return self._client.request(
            RequestOptions(method="GET", path=f"/audiences/{quote(id, safe='')}/design", method_options=options)
        )

    def update_design(
        self, id: str, design: NewsletterDesign, options: MethodOptions | None = None
    ) -> NewsletterDesignState:
        return self._client.request(
            RequestOptions(method="PUT", path=f"/audiences/{quote(id, safe='')}/design", body=design, method_options=options)
        )

    def publish_design(
        self, id: str, expected_draft: NewsletterDesign, options: MethodOptions | None = None
    ) -> NewsletterDesignState:
        body: PublishAudienceDesignBody = {"expected_draft": expected_draft}
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"/audiences/{quote(id, safe='')}/design/publish",
                body=body,
                method_options=options,
            )
        )

    def preview_design(
        self, id: str, params: PreviewAudienceDesignParams | None = None, options: MethodOptions | None = None
    ) -> NewsletterDesignPreview:
        """Show a design on a sample email. The design need not be saved."""
        return self._client.request(
            RequestOptions(
                method="POST",
                path=f"/audiences/{quote(id, safe='')}/design/preview",
                body=params or {},
                method_options=options,
            )
        )

    def get(self, id: str, options: MethodOptions | None = None) -> Audience:
        return self._client.request(
            RequestOptions(method="GET", path=f"/audiences/{quote(id, safe='')}", method_options=options)
        )

    def update(self, id: str, params: UpdateAudienceParams, options: MethodOptions | None = None) -> Audience:
        return self._client.request(
            RequestOptions(method="PATCH", path=f"/audiences/{quote(id, safe='')}", body=params, method_options=options)
        )

    def delete(self, id: str, options: MethodOptions | None = None) -> None:
        self._client.request(
            RequestOptions(method="DELETE", path=f"/audiences/{quote(id, safe='')}", method_options=options)
        )


class AsyncSubscribers:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def add(
        self, audience_id: str, params: AddSubscriberParams, options: MethodOptions | None = None
    ) -> SubscriberResult:
        return await self._client.request(
            RequestOptions(method="POST", path=_subs(audience_id), body=params, method_options=options)
        )

    async def add_batch(
        self, audience_id: str, params: AddSubscribersBatchParams, options: MethodOptions | None = None
    ) -> AddSubscribersBatchResult:
        return await self._client.request(
            RequestOptions(method="POST", path=f"{_subs(audience_id)}/batch", body=params, method_options=options)
        )

    async def list(
        self, audience_id: str, params: ListSubscribersParams | None = None, options: MethodOptions | None = None
    ) -> PaginatedResponse:
        return await self._client.request(
            RequestOptions(
                method="GET",
                path=_subs(audience_id),
                query={
                    "cursor": params.get("cursor") if params else None,
                    "limit": params.get("limit") if params else None,
                    "status": params.get("status") if params else None,
                    "email": params.get("email") if params else None,
                },
                method_options=options,
            )
        )

    def list_auto_paginating(
        self, audience_id: str, *, limit: int | None = None, status: str | None = None, email: str | None = None
    ) -> AsyncPage[Subscriber]:
        return AsyncPage(self._client, _subs(audience_id), {"limit": limit, "status": status, "email": email})

    async def get(self, audience_id: str, subscriber_id: str, options: MethodOptions | None = None) -> Subscriber:
        return await self._client.request(
            RequestOptions(method="GET", path=_member(audience_id, subscriber_id), method_options=options)
        )

    async def get_by_email(self, audience_id: str, email: str, options: MethodOptions | None = None) -> Subscriber:
        return await self._client.request(
            RequestOptions(
                method="GET", path=f"{_subs(audience_id)}/by-email/{quote(email, safe='')}", method_options=options
            )
        )

    async def update(
        self, audience_id: str, subscriber_id: str, params: UpdateSubscriberParams, options: MethodOptions | None = None
    ) -> Subscriber:
        return await self._client.request(
            RequestOptions(
                method="PATCH", path=_member(audience_id, subscriber_id), body=params, method_options=options
            )
        )

    async def unsubscribe(
        self,
        audience_id: str,
        subscriber_id: str,
        params: UnsubscribeSubscriberParams | None = None,
        options: MethodOptions | None = None,
    ) -> Subscriber:
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_member(audience_id, subscriber_id)}/unsubscribe",
                body=params,
                method_options=options,
            )
        )

    async def resubscribe(
        self,
        audience_id: str,
        subscriber_id: str,
        params: ResubscribeSubscriberParams,
        options: MethodOptions | None = None,
    ) -> Subscriber:
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_member(audience_id, subscriber_id)}/resubscribe",
                body=params,
                method_options=options,
            )
        )

    async def resend_confirmation(
        self,
        audience_id: str,
        params: ResendSubscriberConfirmationParams | None = None,
        options: MethodOptions | None = None,
    ) -> ConfirmationResend:
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_subs(audience_id)}/resend-confirmation",
                body=params or {},
                method_options=options,
            )
        )

    async def remove(self, audience_id: str, subscriber_id: str, options: MethodOptions | None = None) -> None:
        await self._client.request(
            RequestOptions(method="DELETE", path=_member(audience_id, subscriber_id), method_options=options)
        )


class AsyncAudienceFeeds:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def get(self, audience_id: str, options: MethodOptions | None = None) -> AudienceFeed:
        return await self._client.request(
            RequestOptions(method="GET", path=_feed(audience_id), method_options=options)
        )

    async def update(
        self,
        audience_id: str,
        params: UpdateAudienceFeedParams,
        options: MethodOptions | None = None,
    ) -> AudienceFeed:
        return await self._client.request(
            RequestOptions(
                method="PATCH",
                path=_feed(audience_id),
                body=params,
                method_options=options,
            )
        )

    async def rotate(self, audience_id: str, options: MethodOptions | None = None) -> AudienceFeed:
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_feed(audience_id)}/rotate",
                method_options=options,
            )
        )

    async def revoke(self, audience_id: str, options: MethodOptions | None = None) -> AudienceFeed:
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_feed(audience_id)}/revoke",
                method_options=options,
            )
        )


class AsyncWelcomeSequences:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def get(self, audience_id: str, options: MethodOptions | None = None) -> WelcomeSequence:
        return await self._client.request(
            RequestOptions(method="GET", path=_welcome(audience_id), method_options=options)
        )

    async def update(
        self,
        audience_id: str,
        params: UpdateWelcomeSequenceParams,
        options: MethodOptions | None = None,
    ) -> WelcomeSequence:
        return await self._client.request(
            RequestOptions(method="PATCH", path=_welcome(audience_id), body=params, method_options=options)
        )

    async def create_step(
        self,
        audience_id: str,
        params: CreateWelcomeStepParams,
        options: MethodOptions | None = None,
    ) -> WelcomeStep:
        """Deprecated. Use the newsletter_flows resource."""
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_welcome(audience_id)}/steps",
                body=params,
                method_options=options,
            )
        )

    async def update_step(
        self,
        audience_id: str,
        step_id: str,
        params: UpdateWelcomeStepParams,
        options: MethodOptions | None = None,
    ) -> WelcomeStep:
        """Deprecated. Use the newsletter_flows resource."""
        return await self._client.request(
            RequestOptions(
                method="PATCH",
                path=_welcome_step(audience_id, step_id),
                body=params,
                method_options=options,
            )
        )

    async def delete_step(
        self, audience_id: str, step_id: str, options: MethodOptions | None = None
    ) -> DeletedWelcomeStep:
        """Deprecated. Use the newsletter_flows resource."""
        return await self._client.request(
            RequestOptions(method="DELETE", path=_welcome_step(audience_id, step_id), method_options=options)
        )


class AsyncSegments:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def list(self, audience_id: str, options: MethodOptions | None = None) -> ListSegmentsResponse:
        return await self._client.request(
            RequestOptions(method="GET", path=_segments(audience_id), method_options=options)
        )

    async def create(
        self,
        audience_id: str,
        params: CreateSegmentParams,
        options: MethodOptions | None = None,
    ) -> Segment:
        return await self._client.request(
            RequestOptions(method="POST", path=_segments(audience_id), body=params, method_options=options)
        )

    async def get(self, audience_id: str, segment_id: str, options: MethodOptions | None = None) -> Segment:
        return await self._client.request(
            RequestOptions(method="GET", path=_segment(audience_id, segment_id), method_options=options)
        )

    async def update(
        self,
        audience_id: str,
        segment_id: str,
        params: UpdateSegmentParams,
        options: MethodOptions | None = None,
    ) -> Segment:
        return await self._client.request(
            RequestOptions(
                method="PATCH",
                path=_segment(audience_id, segment_id),
                body=params,
                method_options=options,
            )
        )

    async def delete(self, audience_id: str, segment_id: str, options: MethodOptions | None = None) -> None:
        await self._client.request(
            RequestOptions(method="DELETE", path=_segment(audience_id, segment_id), method_options=options)
        )


class AsyncAudienceWebsites:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def get(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        return await self._client.request(
            RequestOptions(
                method="GET",
                path=_website(audience_id),
                method_options=options,
            )
        )

    async def update(
        self, audience_id: str, params: UpdateNewsletterWebsiteParams, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        """Change only the fields sent. Readers of a published website see the change at once."""
        return await self._client.request(
            RequestOptions(
                method="PATCH",
                path=_website(audience_id),
                body=params,
                method_options=options,
            )
        )

    async def preview(
        self, audience_id: str, params: PreviewNewsletterWebsiteParams | None = None, options: MethodOptions | None = None
    ) -> NewsletterWebsitePreview:
        """Show a change on a page that opens for 1 hour, and save nothing."""
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_website(audience_id)}/preview",
                body=params or {},
                method_options=options,
            )
        )

    async def publish(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_website(audience_id)}/publish",
                method_options=options,
            )
        )

    async def unpublish(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_website(audience_id)}/unpublish",
                method_options=options,
            )
        )

    async def set_domain(
        self, audience_id: str, params: SetNewsletterWebsiteDomainParams, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        """Serve the website on your own domain. The result lists the DNS records to add."""
        return await self._client.request(
            RequestOptions(
                method="PUT",
                path=f"{_website(audience_id)}/domain",
                body=params,
                method_options=options,
            )
        )

    async def remove_domain(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        return await self._client.request(
            RequestOptions(
                method="DELETE",
                path=f"{_website(audience_id)}/domain",
                method_options=options,
            )
        )

    async def check_domain(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> NewsletterWebsite:
        """Look up the DNS records now."""
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"{_website(audience_id)}/domain/check",
                method_options=options,
            )
        )


class AsyncAudienceAuthors:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def list(
        self, audience_id: str, options: MethodOptions | None = None
    ) -> ListNewsletterAuthorsResponse:
        return await self._client.request(
            RequestOptions(
                method="GET",
                path=_authors(audience_id),
                method_options=options,
            )
        )

    async def create(
        self, audience_id: str, params: CreateNewsletterAuthorParams, options: MethodOptions | None = None
    ) -> NewsletterAuthor:
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=_authors(audience_id),
                body=params,
                method_options=options,
            )
        )

    async def update(
        self, audience_id: str, author_id: str, params: UpdateNewsletterAuthorParams, options: MethodOptions | None = None
    ) -> NewsletterAuthor:
        return await self._client.request(
            RequestOptions(
                method="PATCH",
                path=_author(audience_id, author_id),
                body=params,
                method_options=options,
            )
        )

    async def delete(
        self, audience_id: str, author_id: str, options: MethodOptions | None = None
    ) -> None:
        await self._client.request(
            RequestOptions(
                method="DELETE",
                path=_author(audience_id, author_id),
                method_options=options,
            )
        )


class AsyncAudiences:
    authors: AsyncAudienceAuthors
    feeds: AsyncAudienceFeeds
    segments: AsyncSegments
    subscribers: AsyncSubscribers
    website: AsyncAudienceWebsites
    welcome_sequence: AsyncWelcomeSequences

    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client
        self.authors = AsyncAudienceAuthors(client)
        self.feeds = AsyncAudienceFeeds(client)
        self.segments = AsyncSegments(client)
        self.subscribers = AsyncSubscribers(client)
        self.website = AsyncAudienceWebsites(client)
        self.welcome_sequence = AsyncWelcomeSequences(client)

    async def create(self, params: CreateAudienceParams, options: MethodOptions | None = None) -> Audience:
        return await self._client.request(
            RequestOptions(method="POST", path="/audiences", body=params, method_options=options)
        )

    async def list(
        self, params: ListAudiencesParams | None = None, options: MethodOptions | None = None
    ) -> PaginatedResponse:
        return await self._client.request(
            RequestOptions(
                method="GET",
                path="/audiences",
                query=_pagination_query(params),
                method_options=options,
            )
        )

    def list_auto_paginating(self, *, limit: int | None = None) -> AsyncPage[Audience]:
        return AsyncPage(self._client, "/audiences", {"limit": limit})

    async def get_design(self, id: str, options: MethodOptions | None = None) -> NewsletterDesignState:
        return await self._client.request(
            RequestOptions(method="GET", path=f"/audiences/{quote(id, safe='')}/design", method_options=options)
        )

    async def update_design(
        self, id: str, design: NewsletterDesign, options: MethodOptions | None = None
    ) -> NewsletterDesignState:
        return await self._client.request(
            RequestOptions(method="PUT", path=f"/audiences/{quote(id, safe='')}/design", body=design, method_options=options)
        )

    async def publish_design(
        self, id: str, expected_draft: NewsletterDesign, options: MethodOptions | None = None
    ) -> NewsletterDesignState:
        body: PublishAudienceDesignBody = {"expected_draft": expected_draft}
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"/audiences/{quote(id, safe='')}/design/publish",
                body=body,
                method_options=options,
            )
        )

    async def preview_design(
        self, id: str, params: PreviewAudienceDesignParams | None = None, options: MethodOptions | None = None
    ) -> NewsletterDesignPreview:
        """Show a design on a sample email. The design need not be saved."""
        return await self._client.request(
            RequestOptions(
                method="POST",
                path=f"/audiences/{quote(id, safe='')}/design/preview",
                body=params or {},
                method_options=options,
            )
        )

    async def get(self, id: str, options: MethodOptions | None = None) -> Audience:
        return await self._client.request(
            RequestOptions(method="GET", path=f"/audiences/{quote(id, safe='')}", method_options=options)
        )

    async def update(self, id: str, params: UpdateAudienceParams, options: MethodOptions | None = None) -> Audience:
        return await self._client.request(
            RequestOptions(method="PATCH", path=f"/audiences/{quote(id, safe='')}", body=params, method_options=options)
        )

    async def delete(self, id: str, options: MethodOptions | None = None) -> None:
        await self._client.request(
            RequestOptions(method="DELETE", path=f"/audiences/{quote(id, safe='')}", method_options=options)
        )
