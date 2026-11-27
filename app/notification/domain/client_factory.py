from typing import Protocol

from app.notification.domain.repository import NotificationRepository


class NotificationClientFactory(Protocol):
    def create(self, bot_token: str, proxy_url: str | None) -> NotificationRepository: ...
