from typing import Protocol

from app.platform.command.domain.model.command_settings import CommandSettings


class CommandSettingsRepository(Protocol):
    def get_by_channel(self, channel_name: str) -> CommandSettings | None: ...

    def save(self, settings: CommandSettings) -> CommandSettings: ...
