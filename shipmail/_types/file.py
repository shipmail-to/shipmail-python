from __future__ import annotations

from typing import Literal, TypedDict


class FileItemUpdatedBy(TypedDict):
    user_id: str
    name: str


class FileItem(TypedDict):
    """A file or folder in the organization's Team space in Drive."""

    object: Literal["file_item"]
    id: str
    kind: Literal["file", "folder"]
    name: str
    parent_id: str | None
    status: Literal["pending", "ready", "trashed"]
    size_bytes: int
    content_type: str | None
    child_count: int | None
    created_at: str
    updated_at: str
    trashed_at: str | None
    updated_by: FileItemUpdatedBy | None


class ListFilesParams(TypedDict, total=False):
    folder_id: str
    cursor: str
    limit: int


class _CreateFileFolderParamsRequired(TypedDict):
    name: str


class CreateFileFolderParams(_CreateFileFolderParamsRequired, total=False):
    parent_id: str | None


class UpdateFileParams(TypedDict, total=False):
    """Send name, parent_id, or both. A None parent_id moves the item to the Team root."""

    name: str
    parent_id: str | None


class FileDownload(TypedDict):
    object: Literal["file_download"]
    url: str
    expires_at: str


class _CreateFileUploadParamsRequired(TypedDict):
    name: str
    size_bytes: int


class CreateFileUploadParams(_CreateFileUploadParamsRequired, total=False):
    content_type: str | None
    parent_id: str | None


class FileUpload(TypedDict):
    object: Literal["file_upload"]
    id: str
    item: FileItem
    part_size_bytes: int
    part_count: int
    expires_at: str


class SignFileUploadPartParams(TypedDict):
    part_number: int
    content_md5: str


class FileUploadPart(TypedDict):
    object: Literal["file_upload_part"]
    part_number: int
    method: Literal["PUT"]
    url: str
    size_bytes: int
    headers: dict[str, str]
