from app.platform.auth.domain.twitch_credentials_repository import TwitchCredentialsRepository


class SaveTwitchCredentialsUseCase:
    def __init__(self, repository: TwitchCredentialsRepository):
        self._repository = repository

    def handle(self, channel_name: str, client_id: str, client_secret: str) -> None:
        self._repository.save_credentials(channel_name, client_id.strip(), client_secret.strip())
