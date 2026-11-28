from __future__ import annotations

from app.platform.command.domain.command_handler import CommandHandler
from app.platform.command.domain.command_router import CommandRouter
from app.platform.command.domain.model.command_settings import CommandSettings


class CommandRouterImpl(CommandRouter):
    def __init__(self):
        self._handlers: dict[str, CommandHandler] = {}

    def apply_bot_name(self, bot_name: str) -> None:
        for handler in self._handlers.values():
            handler.apply_bot_name(bot_name)

    def register_command_handler(self, name: str, handler: CommandHandler) -> None:
        self._handlers[name] = handler

    def get_command_handler(self, message: str, settings: CommandSettings) -> CommandHandler | None:
        if not message.startswith(settings.prefix):
            return None

        without_prefix = message[len(settings.prefix) :].strip()
        if not without_prefix:
            return None

        spoken_name = without_prefix.split(" ", 1)[0]
        command_key = settings.key_for(spoken_name)
        if command_key is None:
            return None
        return self._handlers.get(command_key)
