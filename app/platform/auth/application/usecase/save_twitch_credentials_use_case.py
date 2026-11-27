from app.platform.auth.domain.twitch_credentials_repository import TwitchCredentialsRepository


class SaveTwitchCredentialsUseCase:
    def __init__(self, repository: TwitchCredentialsRepository):
        self._repository = repository

    def handle(self, client_id: str, client_secret: str) -> None:
        self._repository.save_credentials(client_id, client_secret)
