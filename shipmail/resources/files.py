from __future__ import annotations

import base64
import hashlib
from typing import TYPE_CHECKING
from urllib.parse import quote

from .._base_client import RequestOptions
from .._errors import ShipmailError
from .._pagination import AsyncPage, SyncPage

if TYPE_CHECKING:
    from .._client import AsyncShipmail, Shipmail
    from .._types.common import MethodOptions, PaginatedResponse
    from .._types.file import (
        CreateFileFolderParams,
        CreateFileUploadParams,
        FileDownload,
        FileItem,
        FileUpload,
        FileUploadPart,
        ListFilesParams,
        SignFileUploadPartParams,
        UpdateFileParams,
    )


def _path(id: str, suffix: str = "") -> str:
    return f"/files/{quote(id, safe='')}{suffix}"


def _upload_path(id: str, suffix: str = "") -> str:
    return f"/files/uploads/{quote(id, safe='')}{suffix}"


def _md5_base64(data: bytes) -> str:
    return base64.b64encode(hashlib.md5(data).digest()).decode("ascii")


def _list_query(params: ListFilesParams | None) -> dict[str, str | int | bool | list[str] | None]:
    return {
        "folder_id": params.get("folder_id") if params else None,
        "cursor": params.get("cursor") if params else None,
        "limit": params.get("limit") if params else None,
    }


def _upload_params(
    name: str, size: int, content_type: str | None, parent_id: str | None
) -> CreateFileUploadParams:
    params: CreateFileUploadParams = {"name": name, "size_bytes": size}
    if content_type is not None:
        params["content_type"] = content_type
    if parent_id is not None:
        params["parent_id"] = parent_id
    return params


def _cancel_request(upload_id: str, options: MethodOptions | None) -> RequestOptions:
    return RequestOptions(
        method="DELETE", path=_upload_path(upload_id), method_options=options, omit_idempotency_key=True
    )


class SyncFiles:
    """Team files and folders in Drive."""

    def __init__(self, client: Shipmail) -> None:
        self._client = client

    def list(
        self, params: ListFilesParams | None = None, options: MethodOptions | None = None
    ) -> PaginatedResponse:
        return self._client.request(
            RequestOptions(method="GET", path="/files", query=_list_query(params), method_options=options)
        )

    def list_auto_paginating(
        self, *, folder_id: str | None = None, limit: int | None = None
    ) -> SyncPage[FileItem]:
        return SyncPage(self._client, "/files", {"folder_id": folder_id, "limit": limit})

    def get(self, id: str, options: MethodOptions | None = None) -> FileItem:
        return self._client.request(RequestOptions(method="GET", path=_path(id), method_options=options))

    def create_folder(self, params: CreateFileFolderParams, options: MethodOptions | None = None) -> FileItem:
        return self._client.request(
            RequestOptions(method="POST", path="/files/folders", body=params, method_options=options)
        )

    def update(self, id: str, params: UpdateFileParams, options: MethodOptions | None = None) -> FileItem:
        return self._client.request(
            RequestOptions(method="PATCH", path=_path(id), body=params, method_options=options)
        )

    def trash(self, id: str, options: MethodOptions | None = None) -> FileItem:
        """Move the item, and a folder's content, to Trash for 30 days."""
        return self._client.request(RequestOptions(method="DELETE", path=_path(id), method_options=options))

    def get_download_url(self, id: str, options: MethodOptions | None = None) -> FileDownload:
        """A 5-minute URL that downloads the file."""
        return self._client.request(
            RequestOptions(method="GET", path=_path(id, "/download"), method_options=options)
        )

    def download(self, id: str, options: MethodOptions | None = None) -> bytes:
        url = self.get_download_url(id, options)["url"]
        response = self._client.fetch_external("GET", url, method_options=options)
        if response.status_code >= 400:
            raise ShipmailError(f"Download failed with status {response.status_code}", status=response.status_code)
        return response.content

    def create_upload(self, params: CreateFileUploadParams, options: MethodOptions | None = None) -> FileUpload:
        return self._client.request(
            RequestOptions(method="POST", path="/files/uploads", body=params, method_options=options)
        )

    def sign_upload_part(
        self, id: str, params: SignFileUploadPartParams, options: MethodOptions | None = None
    ) -> FileUploadPart:
        return self._client.request(
            RequestOptions(method="POST", path=_upload_path(id, "/parts"), body=params, method_options=options)
        )

    def complete_upload(self, id: str, options: MethodOptions | None = None) -> FileItem:
        return self._client.request(
            RequestOptions(method="POST", path=_upload_path(id, "/complete"), method_options=options)
        )

    def cancel_upload(self, id: str, options: MethodOptions | None = None) -> None:
        self._client.request(RequestOptions(method="DELETE", path=_upload_path(id), method_options=options))

    def upload(
        self,
        name: str,
        data: bytes,
        *,
        content_type: str | None = None,
        parent_id: str | None = None,
        options: MethodOptions | None = None,
    ) -> FileItem:
        """Upload a file of up to 2 GB into Team: start, send each part with its MD5, complete.

        A failed upload is cancelled, so its start, part and complete calls send no
        Idempotency-Key, even one in options or the default headers: a replayed start would
        return the cancelled upload. A name already used gets a numbered suffix.
        """
        upload: FileUpload = self._client.request(
            RequestOptions(
                method="POST",
                path="/files/uploads",
                body=_upload_params(name, len(data), content_type, parent_id),
                method_options=options,
                omit_idempotency_key=True,
            )
        )
        try:
            size = upload["part_size_bytes"]
            for number in range(1, upload["part_count"] + 1):
                part = data[(number - 1) * size : number * size]
                signed: FileUploadPart = self._client.request(
                    RequestOptions(
                        method="POST",
                        path=_upload_path(upload["id"], "/parts"),
                        body={"part_number": number, "content_md5": _md5_base64(part)},
                        method_options=options,
                        omit_idempotency_key=True,
                    )
                )
                response = self._client.fetch_external(
                    signed["method"],
                    signed["url"],
                    headers=signed["headers"],
                    content=part,
                    method_options=options,
                )
                if response.status_code >= 400:
                    raise ShipmailError(
                        f"Upload of part {number} failed with status {response.status_code}",
                        status=response.status_code,
                    )
            return self._client.request(
                RequestOptions(
                    method="POST",
                    path=_upload_path(upload["id"], "/complete"),
                    method_options=options,
                    omit_idempotency_key=True,
                )
            )
        except Exception:
            try:
                self._client.request(_cancel_request(upload["id"], options))
            except ShipmailError:
                pass
            raise


class AsyncFiles:
    """Team files and folders in Drive."""

    def __init__(self, client: AsyncShipmail) -> None:
        self._client = client

    async def list(
        self, params: ListFilesParams | None = None, options: MethodOptions | None = None
    ) -> PaginatedResponse:
        return await self._client.request(
            RequestOptions(method="GET", path="/files", query=_list_query(params), method_options=options)
        )

    def list_auto_paginating(
        self, *, folder_id: str | None = None, limit: int | None = None
    ) -> AsyncPage[FileItem]:
        return AsyncPage(self._client, "/files", {"folder_id": folder_id, "limit": limit})

    async def get(self, id: str, options: MethodOptions | None = None) -> FileItem:
        return await self._client.request(RequestOptions(method="GET", path=_path(id), method_options=options))

    async def create_folder(
        self, params: CreateFileFolderParams, options: MethodOptions | None = None
    ) -> FileItem:
        return await self._client.request(
            RequestOptions(method="POST", path="/files/folders", body=params, method_options=options)
        )

    async def update(self, id: str, params: UpdateFileParams, options: MethodOptions | None = None) -> FileItem:
        return await self._client.request(
            RequestOptions(method="PATCH", path=_path(id), body=params, method_options=options)
        )

    async def trash(self, id: str, options: MethodOptions | None = None) -> FileItem:
        """Move the item, and a folder's content, to Trash for 30 days."""
        return await self._client.request(
            RequestOptions(method="DELETE", path=_path(id), method_options=options)
        )

    async def get_download_url(self, id: str, options: MethodOptions | None = None) -> FileDownload:
        """A 5-minute URL that downloads the file."""
        return await self._client.request(
            RequestOptions(method="GET", path=_path(id, "/download"), method_options=options)
        )

    async def download(self, id: str, options: MethodOptions | None = None) -> bytes:
        signed = await self.get_download_url(id, options)
        response = await self._client.fetch_external("GET", signed["url"], method_options=options)
        if response.status_code >= 400:
            raise ShipmailError(f"Download failed with status {response.status_code}", status=response.status_code)
        return response.content

    async def create_upload(
        self, params: CreateFileUploadParams, options: MethodOptions | None = None
    ) -> FileUpload:
        return await self._client.request(
            RequestOptions(method="POST", path="/files/uploads", body=params, method_options=options)
        )

    async def sign_upload_part(
        self, id: str, params: SignFileUploadPartParams, options: MethodOptions | None = None
    ) -> FileUploadPart:
        return await self._client.request(
            RequestOptions(method="POST", path=_upload_path(id, "/parts"), body=params, method_options=options)
        )

    async def complete_upload(self, id: str, options: MethodOptions | None = None) -> FileItem:
        return await self._client.request(
            RequestOptions(method="POST", path=_upload_path(id, "/complete"), method_options=options)
        )

    async def cancel_upload(self, id: str, options: MethodOptions | None = None) -> None:
        await self._client.request(
            RequestOptions(method="DELETE", path=_upload_path(id), method_options=options)
        )

    async def upload(
        self,
        name: str,
        data: bytes,
        *,
        content_type: str | None = None,
        parent_id: str | None = None,
        options: MethodOptions | None = None,
    ) -> FileItem:
        """Upload a file of up to 2 GB into Team: start, send each part with its MD5, complete.

        A failed upload is cancelled, so its start, part and complete calls send no
        Idempotency-Key, even one in options or the default headers: a replayed start would
        return the cancelled upload. A name already used gets a numbered suffix.
        """
        upload: FileUpload = await self._client.request(
            RequestOptions(
                method="POST",
                path="/files/uploads",
                body=_upload_params(name, len(data), content_type, parent_id),
                method_options=options,
                omit_idempotency_key=True,
            )
        )
        try:
            size = upload["part_size_bytes"]
            for number in range(1, upload["part_count"] + 1):
                part = data[(number - 1) * size : number * size]
                signed: FileUploadPart = await self._client.request(
                    RequestOptions(
                        method="POST",
                        path=_upload_path(upload["id"], "/parts"),
                        body={"part_number": number, "content_md5": _md5_base64(part)},
                        method_options=options,
                        omit_idempotency_key=True,
                    )
                )
                response = await self._client.fetch_external(
                    signed["method"],
                    signed["url"],
                    headers=signed["headers"],
                    content=part,
                    method_options=options,
                )
                if response.status_code >= 400:
                    raise ShipmailError(
                        f"Upload of part {number} failed with status {response.status_code}",
                        status=response.status_code,
                    )
            return await self._client.request(
                RequestOptions(
                    method="POST",
                    path=_upload_path(upload["id"], "/complete"),
                    method_options=options,
                    omit_idempotency_key=True,
                )
            )
        except Exception:
            try:
                await self._client.request(_cancel_request(upload["id"], options))
            except ShipmailError:
                pass
            raise
