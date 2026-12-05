from app.common.infrastructure.db.session_scoped_factory import SessionScopedFactory
from app.common.infrastructure.db.types import SessionFactory
from app.core.logger.domain.logger import Logger
from app.platform.auth.domain.twitch_credentials_repository import TwitchCredentialsRepository
from app.platform.auth.platform_auth import PlatformAuth


class HandleTokenCheckerUseCase:
    def __init__(
        self,
        platform_auth: PlatformAuth,
        session_factory: SessionFactory,
        twitch_credentials_repository_factory: SessionScopedFactory[TwitchCredentialsRepository],
        logger: Logger,
    ):
        self._platform_auth = platform_auth
        self._session_factory = session_factory
        self._twitch_credentials_repository_factory = twitch_credentials_repository_factory
        self._logger = logger.create_child(__name__)

    async def handle(self, channel_name: str | None) -> None:
        if not channel_name:
            return
        with self._session_factory() as session:
            credentials = self._twitch_credentials_repository_factory.get(session).get_by_channel(channel_name)
        if credentials is None or not credentials.client_id or not credentials.client_secret:
            self._logger.log_info("Клиент Twitch не задан")
            return
        self._platform_auth.set_credentials(credentials.client_id, credentials.client_secret)
        if not self._platform_auth.refresh_token:
            return

        token_is_valid = await self._platform_auth.check_token_is_valid()
        self._logger.log_info(f"Статус токена: {'действителен' if token_is_valid else 'недействителен'}")
        if not token_is_valid:
            await self._platform_auth.update_access_token()
            self._logger.log_info("Токен обновлён")
