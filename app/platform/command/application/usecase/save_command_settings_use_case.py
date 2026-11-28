from app.platform.command.domain.command_settings_repository import CommandSettingsRepository
from app.platform.command.domain.model.command_settings import CommandSettings


class SaveCommandSettingsUseCase:
    def __init__(self, repository: CommandSettingsRepository):
        self._repository = repository

    def handle(self, settings: CommandSettings) -> CommandSettings:
        return self._repository.save(settings)
