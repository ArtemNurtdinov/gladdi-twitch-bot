from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.notification.domain.model.telegram_settings import TelegramSettings
from app.notification.domain.telegram_settings_repository import TelegramSettingsRepository
from app.notification.infrastructure.db.telegram_settings import TelegramSettingsRow

_SETTINGS_ROW_ID = 1


class TelegramSettingsRepositoryImpl(TelegramSettingsRepository):
    def __init__(self, session: Session):
        self._session = session

    def get_settings(self) -> TelegramSettings | None:
        row: TelegramSettingsRow | None = self._session.execute(
            select(TelegramSettingsRow).where(TelegramSettingsRow.id == _SETTINGS_ROW_ID)
        ).scalar_one_or_none()
        if row is None:
            return None
        return row.to_domain()

    def save_settings(self, bot_token: str | None, group_id: int | None, proxy_url: str | None) -> None:
        row: TelegramSettingsRow | None = self._session.execute(
            select(TelegramSettingsRow).where(TelegramSettingsRow.id == _SETTINGS_ROW_ID)
        ).scalar_one_or_none()
        updated_at = datetime.now(UTC)
        if row:
            row.bot_token = bot_token
            row.group_id = group_id
            row.proxy_url = proxy_url
            row.updated_at = updated_at
            return
        self._session.add(
            TelegramSettingsRow(
                id=_SETTINGS_ROW_ID,
                bot_token=bot_token,
                group_id=group_id,
                proxy_url=proxy_url,
                updated_at=updated_at,
            )
        )
