import httpx
import pytest

from app.domain.content_module.content_exceptions import DriveFileNotAccessible
from app.services.content_module.lessons.drive_file_checker import (
    GoogleDriveFileChecker,
)


async def test_missing_file_raises():
    def handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://drive.google.com/file/d/abc/preview"
        return httpx.Response(404)

    transport = httpx.MockTransport(handler)

    with pytest.raises(DriveFileNotAccessible) as exc:
        await GoogleDriveFileChecker(transport).ensure_accessible("abc")

    assert str(exc.value) == "O arquivo não existe no Google Drive. Confira o link."
