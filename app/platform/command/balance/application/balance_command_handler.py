from datetime import UTC, datetime

from app.platform.command.balance.application.handle_balance_use_case import HandleBalanceUseCase
from app.platform.command.balance.application.model import BalanceDTO
from app.platform.command.domain.command_handler import CommandHandler
from app.platform.command.domain.model.command_settings import CommandSettings


class BalanceCommandHandler(CommandHandler):
    def __init__(self, handle_balance_use_case: HandleBalanceUseCase):
        self._handle_balance_use_case = handle_balance_use_case
        self._bot_name: str | None = None

    def apply_bot_name(self, bot_name) -> None:
        self._bot_name = bot_name

    async def handle(self, channel_name: str, user_name: str, message: str, settings: CommandSettings) -> str:
        balance = BalanceDTO(
            channel_name=channel_name,
            display_name=user_name,
            user_name=user_name.lower(),
            bot_nick=self._bot_name.lower(),
            occurred_at=datetime.now(UTC),
            message=message,
        )

        result = await self._handle_balance_use_case.handle(balance)
        return result
