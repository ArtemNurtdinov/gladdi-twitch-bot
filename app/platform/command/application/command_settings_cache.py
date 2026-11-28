from app.common.infrastructure.db.session_scoped_factory import SessionScopedFactory
from app.common.infrastructure.db.types import SessionFactory
from app.platform.command.domain.command_settings_repository import CommandSettingsRepository
from app.platform.command.domain.model.command_settings import CommandSettings


class CommandSettingsCache:
    def __init__(
        self,
        repository_factory: SessionScopedFactory[CommandSettingsRepository],
        session_ro_factory: SessionFactory,
    ):
        self._repository_factory = repository_factory
        self._session_ro_factory = session_ro_factory
        self._by_channel: dict[str, CommandSettings] = {}

    def get(self, channel_name: str | None) -> CommandSettings:
        if not channel_name:
            return CommandSettings.defaults()
        cached = self._by_channel.get(channel_name)
        if cached is not None:
            return cached
        settings = self._load(channel_name)
        self._by_channel[channel_name] = settings
        return settings

    def remember(self, settings: CommandSettings) -> None:
        if settings.channel_name:
            self._by_channel[settings.channel_name] = settings

    def _load(self, channel_name: str) -> CommandSettings:
        with self._session_ro_factory() as session:
            stored = self._repository_factory.get(session).get_by_channel(channel_name)
        if stored is None:
            return CommandSettings.defaults().for_channel(channel_name)
        return stored
