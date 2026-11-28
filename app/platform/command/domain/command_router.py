from abc import ABC, abstractmethod

from app.platform.command.domain.command_handler import CommandHandler
from app.platform.command.domain.model.command_settings import CommandSettings


class CommandRouter(ABC):
    @abstractmethod
    def apply_bot_name(self, bot_name: str) -> None: ...

    @abstractmethod
    def register_command_handler(self, name: str, handler: CommandHandler) -> None: ...

    @abstractmethod
    def get_command_handler(self, message: str, settings: CommandSettings) -> CommandHandler | None: ...
