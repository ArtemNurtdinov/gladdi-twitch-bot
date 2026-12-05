from dataclasses import dataclass

from app.notification.domain.telegram_settings_repository import TelegramSettingsRepository


@dataclass(frozen=True)
class TelegramSettingsStatus:
    configured: bool
    group_id: int | None
    proxy_url: str | None


class GetTelegramSettingsStatusUseCase:
    def __init__(self, repository: TelegramSettingsRepository):
        self._repository = repository

    def handle(self, channel_name: str) -> TelegramSettingsStatus:
        settings = self._repository.get_by_channel(channel_name)
        if settings is None:
            return TelegramSettingsStatus(configured=False, group_id=None, proxy_url=None)
        return TelegramSettingsStatus(configured=bool(settings.bot_token), group_id=settings.group_id, proxy_url=settings.proxy_url)
