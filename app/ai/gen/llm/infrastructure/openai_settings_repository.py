from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.gen.llm.domain.model.openai_settings import OpenAISettings
from app.ai.gen.llm.domain.openai_settings_repository import OpenAISettingsRepository
from app.ai.gen.llm.infrastructure.db.openai_settings import OpenAISettingsRow

_SETTINGS_ROW_ID = 1


class OpenAISettingsRepositoryImpl(OpenAISettingsRepository):
    def __init__(self, session: Session):
        self._session = session

    def get_settings(self) -> OpenAISettings | None:
        row: OpenAISettingsRow | None = self._session.execute(
            select(OpenAISettingsRow).where(OpenAISettingsRow.id == _SETTINGS_ROW_ID)
        ).scalar_one_or_none()
        if row is None:
            return None
        return row.to_domain()

    def save_api_key(self, api_key: str) -> None:
        row: OpenAISettingsRow | None = self._session.execute(
            select(OpenAISettingsRow).where(OpenAISettingsRow.id == _SETTINGS_ROW_ID)
        ).scalar_one_or_none()
        updated_at = datetime.now(UTC)
        if row:
            row.api_key = api_key
            row.updated_at = updated_at
            return
        self._session.add(OpenAISettingsRow(id=_SETTINGS_ROW_ID, api_key=api_key, updated_at=updated_at))
