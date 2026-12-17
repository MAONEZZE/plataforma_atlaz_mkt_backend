from typing import Protocol

import httpx
import structlog

from app.domain.content_module.content_exceptions import DriveFileNotAccessible

logger = structlog.get_logger()


class DriveFileChecker(Protocol):
    async def ensure_accessible(self, file_id: str) -> None: ...


class GoogleDriveFileChecker:
    def __init__(self, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._transport = transport

    async def ensure_accessible(self, file_id: str) -> None:
        url = f"https://drive.google.com/file/d/{file_id}/preview"
        try:
            async with httpx.AsyncClient(
                transport=self._transport,
                timeout=5,
                follow_redirects=False,
            ) as client:
                response = await client.get(url)
        except httpx.HTTPError:
            logger.warning("drive_check_failed", file_id=file_id)
            return
        if response.status_code == 404:
            raise DriveFileNotAccessible(
                "O arquivo não existe no Google Drive. Confira o link."
            )
        if response.status_code == 401:
            raise DriveFileNotAccessible(
                'O arquivo é privado. No Google Drive, compartilhe como "Qualquer pessoa com o link".'
            )
