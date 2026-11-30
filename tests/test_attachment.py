import base64
from pathlib import Path

import pytest

from shipmail import Attachment, attachment_from_path, content_type_for_filename


def test_content_type_for_filename_maps_known_extensions() -> None:
    assert content_type_for_filename("Invoice.PDF") == "application/pdf"
    assert content_type_for_filename("photo.jpeg") == "image/jpeg"


@pytest.mark.parametrize("name", ["archive.unknown", "README", ".env"])
def test_content_type_for_filename_falls_back(name: str) -> None:
    assert content_type_for_filename(name) == "application/octet-stream"


def test_attachment_from_path_reads_name_type_and_base64(tmp_path: Path) -> None:
    file = tmp_path / "notes.txt"
    file.write_bytes(b"hello")

    attachment: Attachment = attachment_from_path(file)

    assert attachment == {
        "filename": "notes.txt",
        "content": base64.b64encode(b"hello").decode("ascii"),
        "content_type": "text/plain",
    }


def test_attachment_from_path_accepts_overrides(tmp_path: Path) -> None:
    file = tmp_path / "data.bin"
    file.write_bytes(bytes([0, 1, 2]))

    assert attachment_from_path(str(file), filename="report.csv", content_type="text/csv") == {
        "filename": "report.csv",
        "content": "AAEC",
        "content_type": "text/csv",
    }


def test_attachment_from_path_infers_type_from_filename_override(tmp_path: Path) -> None:
    file = tmp_path / "upload"
    file.write_bytes(b"x")

    assert attachment_from_path(file, filename="scan.png")["content_type"] == "image/png"
