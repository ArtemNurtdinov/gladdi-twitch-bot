import telegram
from sqlalchemy.orm import Session
from telegram.request import HTTPXRequest

from app.common.infrastructure.db.session_scoped_factory import SessionScopedFactory
from app.core.logger.domain.logger import Logger
from app.notification.domain.repository import NotificationRepository
from app.notification.domain.telegram_settings_repository import TelegramSettingsRepository
from app.notification.infrastructure.repository import NotificationRepositoryImpl, NullNotificationRepository
from app.notification.infrastructure.telegram_settings_repository import TelegramSettingsRepositoryImpl

_CONNECT_TIMEOUT_SECONDS = 30.0
_READ_TIMEOUT_SECONDS = 30.0
_WRITE_TIMEOUT_SECONDS = 30.0
_POOL_TIMEOUT_SECONDS = 30.0


class NotificationContainer:
    def __init__(self, logger: Logger):
        self._logger = logger
        self.telegram_settings_repository_factory = SessionScopedFactory(self._telegram_settings_repository)

    def _telegram_settings_repository(self, session: Session) -> TelegramSettingsRepository:
        return TelegramSettingsRepositoryImpl(session)

    def create(self, bot_token: str, proxy_url: str | None) -> NotificationRepository:
        if not bot_token:
            self._logger.log_info("Telegram не настроен, уведомления отключены")
            return NullNotificationRepository()
        http_request = HTTPXRequest(
            connection_pool_size=10,
            connect_timeout=_CONNECT_TIMEOUT_SECONDS,
            read_timeout=_READ_TIMEOUT_SECONDS,
            write_timeout=_WRITE_TIMEOUT_SECONDS,
            pool_timeout=_POOL_TIMEOUT_SECONDS,
            proxy_url=proxy_url,
        )
        tg_bot = telegram.Bot(token=bot_token, request=http_request)
        return NotificationRepositoryImpl(tg_bot, self._logger)
