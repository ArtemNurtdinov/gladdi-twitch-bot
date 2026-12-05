from app.platform.auth.domain.model.twitch_credentials import TwitchCredentials
from app.platform.auth.domain.twitch_credentials_repository import TwitchCredentialsRepository


class GetTwitchCredentialsUseCase:
    def __init__(self, repository: TwitchCredentialsRepository):
        self._repository = repository

    def handle(self, channel_name: str) -> TwitchCredentials | None:
        credentials = self._repository.get_by_channel(channel_name)
        if credentials is None or not credentials.client_id or not credentials.client_secret:
            return None
        return credentials
