from abc import ABC, abstractmethod

from app.notification.domain.model.telegram_settings import TelegramSettings


class TelegramSettingsRepository(ABC):
    @abstractmethod
    def get_settings(self) -> TelegramSettings | None: ...

    @abstractmethod
    def save_settings(self, bot_token: str | None, group_id: int | None, proxy_url: str | None) -> None: ...
