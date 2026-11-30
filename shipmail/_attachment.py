from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Optional, Union

from ._types import Attachment

_CONTENT_TYPES_BY_EXTENSION = {
    "csv": "text/csv",
    "doc": "application/msword",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "eml": "message/rfc822",
    "gif": "image/gif",
    "gz": "application/gzip",
    "heic": "image/heic",
    "htm": "text/html",
    "html": "text/html",
    "ics": "text/calendar",
    "jpeg": "image/jpeg",
    "jpg": "image/jpeg",
    "js": "text/javascript",
    "json": "application/json",
    "m4a": "audio/mp4",
    "md": "text/markdown",
    "mov": "video/quicktime",
    "mp3": "audio/mpeg",
    "mp4": "video/mp4",
    "odp": "application/vnd.oasis.opendocument.presentation",
    "ods": "application/vnd.oasis.opendocument.spreadsheet",
    "odt": "application/vnd.oasis.opendocument.text",
    "pdf": "application/pdf",
    "png": "image/png",
    "ppt": "application/vnd.ms-powerpoint",
    "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "rtf": "application/rtf",
    "svg": "image/svg+xml",
    "tar": "application/x-tar",
    "tif": "image/tiff",
    "tiff": "image/tiff",
    "txt": "text/plain",
    "vcf": "text/vcard",
    "wav": "audio/wav",
    "webp": "image/webp",
    "xls": "application/vnd.ms-excel",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "xml": "application/xml",
    "zip": "application/zip",
}


def content_type_for_filename(filename: str) -> str:
    """The MIME type for a filename's extension, or ``application/octet-stream`` when it is unknown."""
    dot = filename.rfind(".")
    extension = filename[dot + 1 :].lower() if dot > 0 else ""
    return _CONTENT_TYPES_BY_EXTENSION.get(extension, "application/octet-stream")


def attachment_from_path(
    path: Union[str, "os.PathLike[str]"],
    *,
    filename: Optional[str] = None,
    content_type: Optional[str] = None,
) -> Attachment:
    """Read a file into an inline base64 attachment for ``messages.send``.

    The filename defaults to the file's name and the content type to the one for its extension.
    """
    file = Path(path)
    name = filename if filename is not None else file.name
    return {
        "filename": name,
        "content": base64.b64encode(file.read_bytes()).decode("ascii"),
        "content_type": content_type if content_type is not None else content_type_for_filename(name),
    }
