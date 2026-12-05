from abc import ABC, abstractmethod

from app.platform.auth.domain.model.twitch_credentials import TwitchCredentials


class TwitchCredentialsRepository(ABC):
    @abstractmethod
    def get_by_channel(self, channel_name: str) -> TwitchCredentials | None: ...

    @abstractmethod
    def save_credentials(self, channel_name: str, client_id: str, client_secret: str) -> None: ...
