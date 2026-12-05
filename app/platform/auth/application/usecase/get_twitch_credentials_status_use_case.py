from app.platform.auth.domain.twitch_credentials_repository import TwitchCredentialsRepository


class GetTwitchCredentialsStatusUseCase:
    def __init__(self, repository: TwitchCredentialsRepository):
        self._repository = repository

    def handle(self, channel_name: str) -> bool:
        credentials = self._repository.get_by_channel(channel_name)
        return credentials is not None and bool(credentials.client_id) and bool(credentials.client_secret)
