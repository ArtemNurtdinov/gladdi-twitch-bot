from app.platform.command.domain.command_settings_repository import CommandSettingsRepository
from app.platform.command.domain.model.command_settings import CommandSettings


class GetCommandSettingsUseCase:
    def __init__(self, repository: CommandSettingsRepository):
        self._repository = repository

    def handle(self, channel_name: str) -> CommandSettings:
        stored = self._repository.get_by_channel(channel_name)
        if stored is None:
            return CommandSettings.defaults().for_channel(channel_name)
        return stored
