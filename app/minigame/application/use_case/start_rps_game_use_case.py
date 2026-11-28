from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta

from app.minigame.application.uow.minigame_uow import MinigameUnitOfWorkFactory
from app.minigame.domain.minigame_repository import MinigameRepository
from app.minigame.domain.model.rps import RPSGame
from app.minigame.infrastructure.minigame_repository import MinigameRepositoryImpl
from app.common.infrastructure.db.session_scoped_factory import SessionScopedFactory
from app.common.infrastructure.db.types import SessionFactory
from app.platform.command.domain.command_settings_repository import CommandSettingsRepository
from app.platform.command.domain.model.command_settings import CommandSettings


class StartRpsGameUseCase:
    RPS_GAME_DURATION_MINUTES = 2
    RPS_BASE_BANK = 2000

    def __init__(
        self,
        minigame_repository: MinigameRepository,
        command_settings_repository_factory: SessionScopedFactory[CommandSettingsRepository],
        session_ro_factory: SessionFactory,
        send_channel_message: Callable[[str], Awaitable[None]],
        minigame_uow: MinigameUnitOfWorkFactory,
    ):
        self._minigame_repository = minigame_repository
        self._command_settings_repository_factory = command_settings_repository_factory
        self._session_ro_factory = session_ro_factory
        self._send_channel_message = send_channel_message
        self._minigame_uow = minigame_uow

    def _settings(self, channel_name: str) -> CommandSettings:
        with self._session_ro_factory() as session:
            stored = self._command_settings_repository_factory.get(session).get_by_channel(channel_name)
        if stored is None:
            return CommandSettings.defaults()
        return stored

    async def start(self, channel_name: str, bot_name: str):
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(minutes=self.RPS_GAME_DURATION_MINUTES)
        game = RPSGame(
            channel_name=channel_name,
            start_time=start_time,
            end_time=end_time,
            bank=self.RPS_BASE_BANK,
            is_active=True,
            winner_choice=None,
            user_choices={},
        )
        self._minigame_repository.save_active_rps_game(channel_name, game)

        settings = self._settings(channel_name)
        game_message = (
            f"✊✌️🖐 НОВАЯ ИГРА КНБ! Банк старт: {self.RPS_BASE_BANK} монет + {MinigameRepositoryImpl.RPS_ENTRY_FEE_PER_USER}"
            f" за каждого участника. "
            f"Участвовать: {settings.prefix}{settings.rps} <камень/ножницы/бумага> — "
            f"взнос {MinigameRepositoryImpl.RPS_ENTRY_FEE_PER_USER} монет. "
            f"Время на голосование: {self.RPS_GAME_DURATION_MINUTES} минуты ⏰"
        )

        await self._send_channel_message(game_message)
        with self._minigame_uow.create() as uow:
            uow.chat_use_case.save_chat_message(
                channel_name=channel_name, user_name=bot_name, content=game_message, current_time=datetime.now(UTC)
            )
