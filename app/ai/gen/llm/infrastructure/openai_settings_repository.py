from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.gen.llm.domain.model.openai_settings import OpenAISettings
from app.ai.gen.llm.domain.openai_settings_repository import OpenAISettingsRepository
from app.ai.gen.llm.infrastructure.db.openai_settings import OpenAISettingsRow


class OpenAISettingsRepositoryImpl(OpenAISettingsRepository):
    def __init__(self, session: Session):
        self._session = session

    def get_by_channel(self, channel_name: str) -> OpenAISettings | None:
        row: OpenAISettingsRow | None = self._session.execute(
            select(OpenAISettingsRow).where(OpenAISettingsRow.channel_name == channel_name)
        ).scalar_one_or_none()
        if row is None:
            return None
        return row.to_domain()

    def save_settings(self, channel_name: str, api_key: str, model: str, proxy_url: str | None) -> None:
        row: OpenAISettingsRow | None = self._session.execute(
            select(OpenAISettingsRow).where(OpenAISettingsRow.channel_name == channel_name)
        ).scalar_one_or_none()
        updated_at = datetime.now(UTC)
        if row:
            row.api_key = api_key
            row.model = model
            row.proxy_url = proxy_url
            row.updated_at = updated_at
            return
        self._session.add(
            OpenAISettingsRow(
                channel_name=channel_name,
                api_key=api_key,
                model=model,
                proxy_url=proxy_url,
                updated_at=updated_at,
            )
        )
