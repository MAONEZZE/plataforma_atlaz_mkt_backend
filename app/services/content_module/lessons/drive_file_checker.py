from typing import Protocol

import httpx

from app.domain.content_module.content_exceptions import DriveFileNotAccessible


class DriveFileChecker(Protocol):
    async def ensure_accessible(self, file_id: str) -> None: ...


class GoogleDriveFileChecker:
    def __init__(self, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._transport = transport

    async def ensure_accessible(self, file_id: str) -> None:
        url = f"https://drive.google.com/file/d/{file_id}/preview"
        async with httpx.AsyncClient(
            transport=self._transport,
            timeout=5,
            follow_redirects=False,
        ) as client:
            response = await client.get(url)
        if response.status_code == 404:
            raise DriveFileNotAccessible(
                "O arquivo não existe no Google Drive. Confira o link."
            )
        if response.status_code == 401:
            raise DriveFileNotAccessible(
                'O arquivo é privado. No Google Drive, compartilhe como "Qualquer pessoa com o link".'
            )
