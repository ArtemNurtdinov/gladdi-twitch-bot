from datetime import UTC, datetime

from app.platform.command.domain.command_handler import CommandHandler
from app.platform.command.domain.model.command_settings import CommandSettings
from app.platform.command.guess.application.handle_guess_use_case import HandleGuessUseCase
from app.platform.command.guess.application.model import GuessNumberDTO


class GuessNumberCommandHandler(CommandHandler):
    def __init__(
        self,
        handle_guess_use_case: HandleGuessUseCase,
    ):
        self._handle_guess_use_case = handle_guess_use_case
        self._bot_name: str | None = None

    def apply_bot_name(self, bot_name) -> None:
        self._bot_name = bot_name

    async def handle(self, channel_name: str, user_name: str, message: str, settings: CommandSettings) -> str:
        tail = message[len(settings.prefix + settings.guess) :].strip()
        number = tail or None

        guess_number = GuessNumberDTO(
            command_prefix=settings.prefix,
            command_guess=settings.guess,
            channel_name=channel_name,
            display_name=user_name,
            user_name=user_name.lower(),
            bot_nick=self._bot_name.lower(),
            occurred_at=datetime.now(UTC),
            guess_input=number,
            message=message,
        )

        return await self._handle_guess_use_case.handle_number(guess_number=guess_number)
