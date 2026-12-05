from app.notification.application.usecase.get_telegram_settings_status_use_case import TelegramSettingsStatus
from app.notification.domain.telegram_settings_repository import TelegramSettingsRepository


class SaveTelegramSettingsUseCase:
    def __init__(self, repository: TelegramSettingsRepository):
        self._repository = repository

    def handle(
        self,
        channel_name: str,
        bot_token: str | None,
        group_id: int | None,
        proxy_url: str | None,
        *,
        token_sent: bool,
        group_sent: bool,
        proxy_sent: bool,
    ) -> TelegramSettingsStatus:
        current = self._repository.get_by_channel(channel_name)
        token = current.bot_token if current else None
        group = current.group_id if current else None
        proxy = current.proxy_url if current else None

        if token_sent:
            stripped_token = bot_token.strip() if bot_token else ""
            if stripped_token:
                token = stripped_token
        if group_sent:
            group = group_id
        if proxy_sent:
            proxy = proxy_url.strip() if proxy_url and proxy_url.strip() else None

        if current is None and token is None and group is None and proxy is None:
            return TelegramSettingsStatus(configured=False, group_id=None, proxy_url=None)

        self._repository.save_settings(channel_name, token, group, proxy)
        return TelegramSettingsStatus(configured=bool(token), group_id=group, proxy_url=proxy)
