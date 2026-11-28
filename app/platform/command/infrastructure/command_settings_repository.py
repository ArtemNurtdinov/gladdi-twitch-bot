from sqlalchemy import select
from sqlalchemy.orm import Session

from app.platform.command.domain.command_settings_repository import CommandSettingsRepository
from app.platform.command.domain.model.command_settings import CommandSettings
from app.platform.command.infrastructure.db.command_settings import CommandSettingsRow


class CommandSettingsRepositoryImpl(CommandSettingsRepository):
    def __init__(self, session: Session):
        self._session = session

    def get_by_channel(self, channel_name: str) -> CommandSettings | None:
        row = self._session.execute(
            select(CommandSettingsRow).where(CommandSettingsRow.channel_name == channel_name)
        ).scalar_one_or_none()
        if row is None:
            return None
        return row.to_domain()

    def save(self, settings: CommandSettings) -> CommandSettings:
        row = self._session.execute(
            select(CommandSettingsRow).where(CommandSettingsRow.channel_name == settings.channel_name)
        ).scalar_one_or_none()
        if row is None:
            row = CommandSettingsRow(channel_name=settings.channel_name)
            self._session.add(row)
        row.prefix = settings.prefix
        row.roll = settings.roll
        row.followage = settings.followage
        row.ask = settings.ask
        row.fight = settings.fight
        row.balance = settings.balance
        row.bonus = settings.bonus
        row.transfer = settings.transfer
        row.shop = settings.shop
        row.buy = settings.buy
        row.equipment = settings.equipment
        row.top = settings.top
        row.bottom = settings.bottom
        row.stats = settings.stats
        row.guess = settings.guess
        row.guess_letter = settings.guess_letter
        row.guess_word = settings.guess_word
        row.rps = settings.rps
        row.help = settings.help
        self._session.flush()
        return row.to_domain()
