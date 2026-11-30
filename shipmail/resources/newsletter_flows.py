from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import quote

from .._base_client import RequestOptions

if TYPE_CHECKING:
    from .._client import AsyncShipmail, Shipmail
    from .._types.common import MethodOptions
    from .._types.newsletter_flow import (
        CreateNewsletterFlowParams,
        GetNewsletterFlowStatsParams,
        ListNewsletterFlowRunsParams,
        ListNewsletterFlowRunsResponse,
        ListNewsletterFlowsParams,
        ListNewsletterFlowsResponse,
        NewsletterFlow,
        NewsletterFlowDetail,
        NewsletterFlowEmail,
        NewsletterFlowStats,
        NewsletterFlowVersion,
        PublishNewsletterFlowParams,
        PublishNewsletterFlowResponse,
        SaveNewsletterFlowDraftParams,
        SaveNewsletterFlowEmailParams,
        StartNewsletterFlowRunsParams,
        StartNewsletterFlowRunsResponse,
        UpdateNewsletterFlowParams,
    )


_BASE = "/newsletter-flows"


def _flow_path(id: str) -> str:
    return f"{_BASE}/{quote(id, safe='')}"


class SyncNewsletterFlows:
    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def list(
        self, params: ListNewsletterFlowsParams | None = None, *, options: MethodOptions | None = None,
    ) -> ListNewsletterFlowsResponse:
        query = {"audience_id": params.get("audience_id")} if params else None
        return self._client.request(
            RequestOptions(method="GET", path=_BASE, query=query, method_options=options)
        )

    def create(
        self, params: CreateNewsletterFlowParams, *, options: MethodOptions | None = None,
    ) -> NewsletterFlowDetail:
        return self._client.request(
            RequestOptions(method="POST", path=_BASE, body=params, method_options=options)
        )

    def get(self, id: str, *, options: MethodOptions | None = None) -> NewsletterFlowDetail:
        return self._client.request(
            RequestOptions(method="GET", path=_flow_path(id), method_options=options)
        )

    def update(
        self, id: str, params: UpdateNewsletterFlowParams, *, options: MethodOptions | None = None,
    ) -> NewsletterFlow:
        return self._client.request(
            RequestOptions(method="PATCH", path=_flow_path(id), body=params, method_options=options)
        )

    def delete(self, id: str, *, options: MethodOptions | None = None) -> None:
        self._client.request(
            RequestOptions(method="DELETE", path=_flow_path(id), method_options=options)
        )

    def save_draft(
        self, id: str, params: SaveNewsletterFlowDraftParams, *, options: MethodOptions | None = None,
    ) -> NewsletterFlowVersion:
        return self._client.request(
            RequestOptions(method="PUT", path=f"{_flow_path(id)}/draft", body=params, method_options=options)
        )

    def publish(
        self, id: str, params: PublishNewsletterFlowParams, *, options: MethodOptions | None = None,
    ) -> PublishNewsletterFlowResponse:
        return self._client.request(
            RequestOptions(method="POST", path=f"{_flow_path(id)}/publish", body=params, method_options=options)
        )

    def resume(self, id: str, *, options: MethodOptions | None = None) -> NewsletterFlow:
        return self._client.request(
            RequestOptions(method="POST", path=f"{_flow_path(id)}/resume", method_options=options)
        )

    def create_email(
        self, id: str, params: SaveNewsletterFlowEmailParams, *, options: MethodOptions | None = None,
    ) -> NewsletterFlowEmail:
        return self._client.request(
            RequestOptions(method="POST", path=f"{_flow_path(id)}/emails", body=params, method_options=options)
        )

    def update_email(
        self, id: str, newsletter_id: str, params: SaveNewsletterFlowEmailParams, *, options: MethodOptions | None = None,
    ) -> NewsletterFlowEmail:
        return self._client.request(
            RequestOptions(
                method="PATCH",
                path=f"{_flow_path(id)}/emails/{quote(newsletter_id, safe='')}",
                body=params,
                method_options=options,
            )
        )

    def stats(
        self, id: str, params: GetNewsletterFlowStatsParams | None = None, *, options: MethodOptions | None = None,
    ) -> NewsletterFlowStats:
        query = {"version_id": params.get("version_id")} if params else None
        return self._client.request(
            RequestOptions(method="GET", path=f"{_flow_path(id)}/stats", query=query, method_options=options)
        )

    def list_runs(
        self, id: str, params: ListNewsletterFlowRunsParams | None = None, *, options: MethodOptions | None = None,
    ) -> ListNewsletterFlowRunsResponse:
        query = {"state": params.get("state"), "subscriber_id": params.get("subscriber_id"), "limit": params.get("limit")} if params else None
        return self._client.request(
            RequestOptions(method="GET", path=f"{_flow_path(id)}/runs", query=query, method_options=options)
        )

    def start_runs(
        self, id: str, params: StartNewsletterFlowRunsParams, *, options: MethodOptions | None = None,
    ) -> StartNewsletterFlowRunsResponse:
        return self._client.request(
            RequestOptions(method="POST", path=f"{_flow_path(id)}/runs", body=params, method_options=options)
        )

    def stop_run(self, id: str, run_id: str, *, options: MethodOptions | None = None) -> None:
        self._client.request(
            RequestOptions(
                method="DELETE",
                path=f"{_flow_path(id)}/runs/{quote(run_id, safe='')}",
                method_options=options,
            )
        )


class AsyncNewsletterFlows:
    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def list(
        self, params: ListNewsletterFlowsParams | None = None, *, options: MethodOptions | None = None,
    ) -> ListNewsletterFlowsResponse:
        query = {"audience_id": params.get("audience_id")} if params else None
        return await self._client.request(
            RequestOptions(method="GET", path=_BASE, query=query, method_options=options)
        )

    async def create(
        self, params: CreateNewsletterFlowParams, *, options: MethodOptions | None = None,
    ) -> NewsletterFlowDetail:
        return await self._client.request(
            RequestOptions(method="POST", path=_BASE, body=params, method_options=options)
        )

    async def get(self, id: str, *, options: MethodOptions | None = None) -> NewsletterFlowDetail:
        return await self._client.request(
            RequestOptions(method="GET", path=_flow_path(id), method_options=options)
        )

    async def update(
        self, id: str, params: UpdateNewsletterFlowParams, *, options: MethodOptions | None = None,
    ) -> NewsletterFlow:
        return await self._client.request(
            RequestOptions(method="PATCH", path=_flow_path(id), body=params, method_options=options)
        )

    async def delete(self, id: str, *, options: MethodOptions | None = None) -> None:
        await self._client.request(
            RequestOptions(method="DELETE", path=_flow_path(id), method_options=options)
        )

    async def save_draft(
        self, id: str, params: SaveNewsletterFlowDraftParams, *, options: MethodOptions | None = None,
    ) -> NewsletterFlowVersion:
        return await self._client.request(
            RequestOptions(method="PUT", path=f"{_flow_path(id)}/draft", body=params, method_options=options)
        )

    async def publish(
        self, id: str, params: PublishNewsletterFlowParams, *, options: MethodOptions | None = None,
    ) -> PublishNewsletterFlowResponse:
        return await self._client.request(
            RequestOptions(method="POST", path=f"{_flow_path(id)}/publish", body=params, method_options=options)
        )

    async def resume(self, id: str, *, options: MethodOptions | None = None) -> NewsletterFlow:
        return await self._client.request(
            RequestOptions(method="POST", path=f"{_flow_path(id)}/resume", method_options=options)
        )

    async def create_email(
        self, id: str, params: SaveNewsletterFlowEmailParams, *, options: MethodOptions | None = None,
    ) -> NewsletterFlowEmail:
        return await self._client.request(
            RequestOptions(method="POST", path=f"{_flow_path(id)}/emails", body=params, method_options=options)
        )

    async def update_email(
        self, id: str, newsletter_id: str, params: SaveNewsletterFlowEmailParams, *, options: MethodOptions | None = None,
    ) -> NewsletterFlowEmail:
        return await self._client.request(
            RequestOptions(
                method="PATCH",
                path=f"{_flow_path(id)}/emails/{quote(newsletter_id, safe='')}",
                body=params,
                method_options=options,
            )
        )

    async def stats(
        self, id: str, params: GetNewsletterFlowStatsParams | None = None, *, options: MethodOptions | None = None,
    ) -> NewsletterFlowStats:
        query = {"version_id": params.get("version_id")} if params else None
        return await self._client.request(
            RequestOptions(method="GET", path=f"{_flow_path(id)}/stats", query=query, method_options=options)
        )

    async def list_runs(
        self, id: str, params: ListNewsletterFlowRunsParams | None = None, *, options: MethodOptions | None = None,
    ) -> ListNewsletterFlowRunsResponse:
        query = {"state": params.get("state"), "subscriber_id": params.get("subscriber_id"), "limit": params.get("limit")} if params else None
        return await self._client.request(
            RequestOptions(method="GET", path=f"{_flow_path(id)}/runs", query=query, method_options=options)
        )

    async def start_runs(
        self, id: str, params: StartNewsletterFlowRunsParams, *, options: MethodOptions | None = None,
    ) -> StartNewsletterFlowRunsResponse:
        return await self._client.request(
            RequestOptions(method="POST", path=f"{_flow_path(id)}/runs", body=params, method_options=options)
        )

    async def stop_run(self, id: str, run_id: str, *, options: MethodOptions | None = None) -> None:
        await self._client.request(
            RequestOptions(
                method="DELETE",
                path=f"{_flow_path(id)}/runs/{quote(run_id, safe='')}",
                method_options=options,
            )
        )
