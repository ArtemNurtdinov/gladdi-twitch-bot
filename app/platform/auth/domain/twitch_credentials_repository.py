from abc import ABC, abstractmethod

from app.platform.auth.domain.model.twitch_credentials import TwitchCredentials


class TwitchCredentialsRepository(ABC):
    @abstractmethod
    def get_credentials(self) -> TwitchCredentials | None: ...

    @abstractmethod
    def save_credentials(self, client_id: str, client_secret: str) -> None: ...
