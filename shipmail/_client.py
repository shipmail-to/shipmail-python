from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

import httpx

from ._base_client import (
    MAX_RETRY_AFTER,
    BaseClient,
    RequestOptions,
    _calculate_backoff,
    _can_retry,
    _is_api_error_body,
    _is_retryable_status,
    _retry_delay,
)
from ._types import MethodOptions
from ._errors import _UNKNOWN_OUTCOME_MESSAGE, APIConnectionError, ShipmailError, map_error_from_response
from .resources.audiences import AsyncAudiences, SyncAudiences
from .resources.automations import AsyncAutomations, SyncAutomations
from .resources.booking_link import AsyncBookingLinks, SyncBookingLinks
from .resources.booking_page import AsyncBookingPages, SyncBookingPages
from .resources.bookings import AsyncBookings, SyncBookings
from .resources.booking_settings import AsyncBookingSettings, SyncBookingSettings
from .resources.calendar import AsyncCalendar, SyncCalendar
from .resources.capabilities import AsyncCapabilities, SyncCapabilities
from .resources.organization import AsyncOrganization, SyncOrganization
from .resources.customers import AsyncCustomers, SyncCustomers
from .resources.docs import AsyncDocs, SyncDocs
from .resources.domains import AsyncDomains, SyncDomains
from .resources.event_queues import AsyncEventQueues, SyncEventQueues
from .resources.files import AsyncFiles, SyncFiles
from .resources.mailboxes import AsyncMailboxes, SyncMailboxes
from .resources.members import AsyncMembers, SyncMembers
from .resources.messages import AsyncMessages, SyncMessages
from .resources.newsletter_flows import AsyncNewsletterFlows, SyncNewsletterFlows
from .resources.newsletters import AsyncNewsletters, SyncNewsletters
from .resources.reply_scans import AsyncReplyScans, SyncReplyScans
from .resources.scheduled_messages import AsyncScheduledMessages, SyncScheduledMessages
from .resources.smtp_credentials import AsyncSmtpCredentials, SyncSmtpCredentials
from .resources.status import AsyncStatus, SyncStatus
from .resources.suppressions import AsyncSuppressions, SyncSuppressions
from .resources.templates import AsyncTemplates, SyncTemplates
from .resources.threads import AsyncThreads, SyncThreads
from .resources.transactional_domains import AsyncTransactionalDomains, SyncTransactionalDomains
from .resources.transactional_senders import AsyncTransactionalSenders, SyncTransactionalSenders
from .resources.webhooks import AsyncWebhooks, SyncWebhooks

logger = logging.getLogger("shipmail")


def _response_error(response: httpx.Response, can_retry: bool) -> ShipmailError:
    request_id = response.headers.get("x-request-id")
    status = response.status_code
    try:
        body = response.json()
    except ValueError:
        body = None

    if _is_api_error_body(body):
        error = map_error_from_response(status, body, request_id)
    else:
        error = ShipmailError(
            f"Request failed with status {status}",
            status=status,
            request_id=request_id,
            retryable=_is_retryable_status(status),
        )

    error.retry_after = _retry_delay(response.headers.get("retry-after"), error)
    error.retryable = can_retry and error.retryable
    if status >= 500 and not can_retry:
        error.args = (_UNKNOWN_OUTCOME_MESSAGE,)
        error.outcome_unknown = True
    return error


class Shipmail(BaseClient):
    audiences: SyncAudiences
    automations: SyncAutomations
    booking_links: SyncBookingLinks
    booking_pages: SyncBookingPages
    bookings: SyncBookings
    booking_settings: SyncBookingSettings
    calendar: SyncCalendar
    capabilities: SyncCapabilities
    customers: SyncCustomers
    docs: SyncDocs
    domains: SyncDomains
    event_queues: SyncEventQueues
    files: SyncFiles
    mailboxes: SyncMailboxes
    members: SyncMembers
    messages: SyncMessages
    newsletter_flows: SyncNewsletterFlows
    newsletters: SyncNewsletters
    organization: SyncOrganization
    reply_scans: SyncReplyScans
    scheduled_messages: SyncScheduledMessages
    smtp_credentials: SyncSmtpCredentials
    suppressions: SyncSuppressions
    templates: SyncTemplates
    threads: SyncThreads
    transactional_domains: SyncTransactionalDomains
    transactional_senders: SyncTransactionalSenders
    webhooks: SyncWebhooks
    status: SyncStatus

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str | None = None,
        max_retries: int | None = None,
        timeout: float | None = None,
        default_headers: dict[str, str] | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        from ._base_client import DEFAULT_BASE_URL, DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT

        super().__init__(
            api_key,
            base_url=base_url or DEFAULT_BASE_URL,
            max_retries=max_retries if max_retries is not None else DEFAULT_MAX_RETRIES,
            timeout=timeout if timeout is not None else DEFAULT_TIMEOUT,
            default_headers=default_headers,
        )
        self._http = httpx.Client(transport=transport) if transport else httpx.Client()
        self.audiences = SyncAudiences(self)
        self.automations = SyncAutomations(self)
        self.booking_links = SyncBookingLinks(self)
        self.booking_pages = SyncBookingPages(self)
        self.bookings = SyncBookings(self)
        self.booking_settings = SyncBookingSettings(self)
        self.calendar = SyncCalendar(self)
        self.capabilities = SyncCapabilities(self)
        self.customers = SyncCustomers(self)
        self.docs = SyncDocs(self)
        self.domains = SyncDomains(self)
        self.event_queues = SyncEventQueues(self)
        self.files = SyncFiles(self)
        self.mailboxes = SyncMailboxes(self)
        self.members = SyncMembers(self)
        self.messages = SyncMessages(self)
        self.newsletter_flows = SyncNewsletterFlows(self)
        self.newsletters = SyncNewsletters(self)
        self.organization = SyncOrganization(self)
        self.reply_scans = SyncReplyScans(self)
        self.scheduled_messages = SyncScheduledMessages(self)
        self.smtp_credentials = SyncSmtpCredentials(self)
        self.suppressions = SyncSuppressions(self)
        self.templates = SyncTemplates(self)
        self.threads = SyncThreads(self)
        self.transactional_domains = SyncTransactionalDomains(self)
        self.transactional_senders = SyncTransactionalSenders(self)
        self.webhooks = SyncWebhooks(self)
        self.status = SyncStatus(self)

    def request(self, options: RequestOptions) -> Any:
        url = self._build_url(options.path, options.query)
        headers = self._build_headers(
            options.method_options, omit_idempotency_key=options.omit_idempotency_key
        )
        effective_timeout = self._get_timeout(options.method_options)
        last_error: ShipmailError | None = None
        can_retry = _can_retry(options, headers)
        retry_after_s: float | None = None

        for attempt in range(self._max_retries + 1):
            if attempt > 0:
                delay = _calculate_backoff(attempt - 1, retry_after_s)
                logger.debug("Retry attempt %d for %s %s after %.1fs", attempt, options.method, options.path, delay)
                time.sleep(delay)

            try:
                request_headers = headers.copy()
                content: bytes | None = None
                json_body: Any = None

                if options.raw_body is not None:
                    request_headers["Content-Type"] = options.content_type or "application/octet-stream"
                    content = options.raw_body
                elif options.body is not None:
                    request_headers["Content-Type"] = "application/json"
                    json_body = options.body

                response = self._http.request(
                    options.method,
                    url,
                    headers=request_headers,
                    content=content,
                    json=json_body,
                    timeout=effective_timeout,
                )
            except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError) as exc:
                last_error = APIConnectionError(str(exc), outcome_unknown=not can_retry)
                if can_retry and attempt < self._max_retries:
                    retry_after_s = None
                    continue
                raise last_error from exc

            if response.status_code == 204:
                return None

            if response.is_success:
                return response.json()

            last_error = _response_error(response, can_retry)
            retry_after_s = last_error.retry_after
            if (
                not can_retry
                or not last_error.retryable
                or attempt >= self._max_retries
                or (retry_after_s is not None and retry_after_s > MAX_RETRY_AFTER)
            ):
                raise last_error

        raise last_error or ShipmailError("Request failed after retries")

    def request_bytes(self, options: RequestOptions) -> bytes:
        url = self._build_url(options.path, options.query)
        headers = self._build_headers(
            options.method_options,
            accept="application/octet-stream",
        )
        effective_timeout = self._get_timeout(options.method_options)
        last_error: ShipmailError | None = None
        can_retry = _can_retry(options, headers)
        retry_after_s: float | None = None

        for attempt in range(self._max_retries + 1):
            if attempt > 0:
                delay = _calculate_backoff(attempt - 1, retry_after_s)
                logger.debug("Retry attempt %d for %s %s after %.1fs", attempt, options.method, options.path, delay)
                time.sleep(delay)

            try:
                response = self._http.request(
                    options.method,
                    url,
                    headers=headers,
                    timeout=effective_timeout,
                )
            except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError) as exc:
                last_error = APIConnectionError(str(exc), outcome_unknown=not can_retry)
                if can_retry and attempt < self._max_retries:
                    retry_after_s = None
                    continue
                raise last_error from exc

            if response.is_success:
                return response.content

            last_error = _response_error(response, can_retry)
            retry_after_s = last_error.retry_after
            if (
                not can_retry
                or not last_error.retryable
                or attempt >= self._max_retries
                or (retry_after_s is not None and retry_after_s > MAX_RETRY_AFTER)
            ):
                raise last_error

        raise last_error or ShipmailError("Request failed after retries")

    def fetch_external(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        content: bytes | None = None,
        method_options: MethodOptions | None = None,
    ) -> httpx.Response:
        """Fetch a storage URL the API signed, such as a file download or an upload part.

        The API key is never sent to it. The client's timeout applies, or the one in method_options.
        """
        try:
            return self._http.request(
                method,
                url,
                headers=headers,
                content=content,
                timeout=self._get_timeout(dict(method_options) if method_options else None),
            )
        except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError) as exc:
            raise APIConnectionError(str(exc)) from exc

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> Shipmail:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


class AsyncShipmail(BaseClient):
    audiences: AsyncAudiences
    automations: AsyncAutomations
    booking_links: AsyncBookingLinks
    booking_pages: AsyncBookingPages
    bookings: AsyncBookings
    booking_settings: AsyncBookingSettings
    calendar: AsyncCalendar
    capabilities: AsyncCapabilities
    customers: AsyncCustomers
    docs: AsyncDocs
    domains: AsyncDomains
    event_queues: AsyncEventQueues
    files: AsyncFiles
    mailboxes: AsyncMailboxes
    members: AsyncMembers
    messages: AsyncMessages
    newsletter_flows: AsyncNewsletterFlows
    newsletters: AsyncNewsletters
    organization: AsyncOrganization
    reply_scans: AsyncReplyScans
    scheduled_messages: AsyncScheduledMessages
    smtp_credentials: AsyncSmtpCredentials
    suppressions: AsyncSuppressions
    templates: AsyncTemplates
    threads: AsyncThreads
    transactional_domains: AsyncTransactionalDomains
    transactional_senders: AsyncTransactionalSenders
    webhooks: AsyncWebhooks
    status: AsyncStatus

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str | None = None,
        max_retries: int | None = None,
        timeout: float | None = None,
        default_headers: dict[str, str] | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        from ._base_client import DEFAULT_BASE_URL, DEFAULT_MAX_RETRIES, DEFAULT_TIMEOUT

        super().__init__(
            api_key,
            base_url=base_url or DEFAULT_BASE_URL,
            max_retries=max_retries if max_retries is not None else DEFAULT_MAX_RETRIES,
            timeout=timeout if timeout is not None else DEFAULT_TIMEOUT,
            default_headers=default_headers,
        )
        self._http = httpx.AsyncClient(transport=transport) if transport else httpx.AsyncClient()
        self.audiences = AsyncAudiences(self)
        self.automations = AsyncAutomations(self)
        self.booking_links = AsyncBookingLinks(self)
        self.booking_pages = AsyncBookingPages(self)
        self.bookings = AsyncBookings(self)
        self.booking_settings = AsyncBookingSettings(self)
        self.calendar = AsyncCalendar(self)
        self.capabilities = AsyncCapabilities(self)
        self.customers = AsyncCustomers(self)
        self.docs = AsyncDocs(self)
        self.domains = AsyncDomains(self)
        self.event_queues = AsyncEventQueues(self)
        self.files = AsyncFiles(self)
        self.mailboxes = AsyncMailboxes(self)
        self.members = AsyncMembers(self)
        self.messages = AsyncMessages(self)
        self.newsletter_flows = AsyncNewsletterFlows(self)
        self.newsletters = AsyncNewsletters(self)
        self.organization = AsyncOrganization(self)
        self.reply_scans = AsyncReplyScans(self)
        self.scheduled_messages = AsyncScheduledMessages(self)
        self.smtp_credentials = AsyncSmtpCredentials(self)
        self.suppressions = AsyncSuppressions(self)
        self.templates = AsyncTemplates(self)
        self.threads = AsyncThreads(self)
        self.transactional_domains = AsyncTransactionalDomains(self)
        self.transactional_senders = AsyncTransactionalSenders(self)
        self.webhooks = AsyncWebhooks(self)
        self.status = AsyncStatus(self)

    async def request(self, options: RequestOptions) -> Any:
        url = self._build_url(options.path, options.query)
        headers = self._build_headers(
            options.method_options, omit_idempotency_key=options.omit_idempotency_key
        )
        effective_timeout = self._get_timeout(options.method_options)
        last_error: ShipmailError | None = None
        can_retry = _can_retry(options, headers)
        retry_after_s: float | None = None

        for attempt in range(self._max_retries + 1):
            if attempt > 0:
                delay = _calculate_backoff(attempt - 1, retry_after_s)
                logger.debug("Retry attempt %d for %s %s after %.1fs", attempt, options.method, options.path, delay)
                await asyncio.sleep(delay)

            try:
                request_headers = headers.copy()
                content: bytes | None = None
                json_body: Any = None

                if options.raw_body is not None:
                    request_headers["Content-Type"] = options.content_type or "application/octet-stream"
                    content = options.raw_body
                elif options.body is not None:
                    request_headers["Content-Type"] = "application/json"
                    json_body = options.body

                response = await self._http.request(
                    options.method,
                    url,
                    headers=request_headers,
                    content=content,
                    json=json_body,
                    timeout=effective_timeout,
                )
            except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError) as exc:
                last_error = APIConnectionError(str(exc), outcome_unknown=not can_retry)
                if can_retry and attempt < self._max_retries:
                    retry_after_s = None
                    continue
                raise last_error from exc

            if response.status_code == 204:
                return None

            if response.is_success:
                return response.json()

            last_error = _response_error(response, can_retry)
            retry_after_s = last_error.retry_after
            if (
                not can_retry
                or not last_error.retryable
                or attempt >= self._max_retries
                or (retry_after_s is not None and retry_after_s > MAX_RETRY_AFTER)
            ):
                raise last_error

        raise last_error or ShipmailError("Request failed after retries")

    async def request_bytes(self, options: RequestOptions) -> bytes:
        url = self._build_url(options.path, options.query)
        headers = self._build_headers(
            options.method_options,
            accept="application/octet-stream",
        )
        effective_timeout = self._get_timeout(options.method_options)
        last_error: ShipmailError | None = None
        can_retry = _can_retry(options, headers)
        retry_after_s: float | None = None

        for attempt in range(self._max_retries + 1):
            if attempt > 0:
                delay = _calculate_backoff(attempt - 1, retry_after_s)
                logger.debug("Retry attempt %d for %s %s after %.1fs", attempt, options.method, options.path, delay)
                await asyncio.sleep(delay)

            try:
                response = await self._http.request(
                    options.method,
                    url,
                    headers=headers,
                    timeout=effective_timeout,
                )
            except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError) as exc:
                last_error = APIConnectionError(str(exc), outcome_unknown=not can_retry)
                if can_retry and attempt < self._max_retries:
                    retry_after_s = None
                    continue
                raise last_error from exc

            if response.is_success:
                return response.content

            last_error = _response_error(response, can_retry)
            retry_after_s = last_error.retry_after
            if (
                not can_retry
                or not last_error.retryable
                or attempt >= self._max_retries
                or (retry_after_s is not None and retry_after_s > MAX_RETRY_AFTER)
            ):
                raise last_error

        raise last_error or ShipmailError("Request failed after retries")

    async def fetch_external(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        content: bytes | None = None,
        method_options: MethodOptions | None = None,
    ) -> httpx.Response:
        """Fetch a storage URL the API signed, such as a file download or an upload part.

        The API key is never sent to it. The client's timeout applies, or the one in method_options.
        """
        try:
            return await self._http.request(
                method,
                url,
                headers=headers,
                content=content,
                timeout=self._get_timeout(dict(method_options) if method_options else None),
            )
        except (httpx.ConnectError, httpx.TimeoutException, httpx.NetworkError) as exc:
            raise APIConnectionError(str(exc)) from exc

    async def aclose(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> AsyncShipmail:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.aclose()
