from datetime import UTC, datetime

from app.minigame.application.model.rps import RpsDTO
from app.minigame.application.use_case.handle_rps_use_case import HandleRpsUseCase
from app.platform.command.domain.command_handler import CommandHandler
from app.platform.command.domain.model.command_settings import CommandSettings


class RpsCommandHandler(CommandHandler):
    def __init__(self, handle_rps_use_case: HandleRpsUseCase):
        self._handle_rps_use_case = handle_rps_use_case
        self._bot_name: str | None = None

    def apply_bot_name(self, bot_name) -> None:
        self._bot_name = bot_name

    async def handle(self, channel_name: str, user_name: str, message: str, settings: CommandSettings) -> str:
        tail = message[len(settings.prefix + settings.rps) :].strip()
        choice = tail or None
        rps = RpsDTO(
            command_name=settings.rps,
            channel_name=channel_name,
            display_name=user_name,
            user_name=user_name.lower(),
            bot_name=self._bot_name.lower(),
            occurred_at=datetime.now(UTC),
            choice_input=choice,
            message=message,
        )

        return await self._handle_rps_use_case.handle(rps=rps)
