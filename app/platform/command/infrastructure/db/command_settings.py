from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.common.infrastructure.db.db import Base
from app.platform.command.domain.model.command_settings import CommandSettings


class CommandSettingsRow(Base):
    __tablename__ = "command_settings"

    channel_name: Mapped[str] = mapped_column(String, primary_key=True)
    prefix: Mapped[str] = mapped_column(String, nullable=False)
    roll: Mapped[str] = mapped_column(String, nullable=False)
    followage: Mapped[str] = mapped_column(String, nullable=False)
    ask: Mapped[str] = mapped_column(String, nullable=False)
    fight: Mapped[str] = mapped_column(String, nullable=False)
    balance: Mapped[str] = mapped_column(String, nullable=False)
    bonus: Mapped[str] = mapped_column(String, nullable=False)
    transfer: Mapped[str] = mapped_column(String, nullable=False)
    shop: Mapped[str] = mapped_column(String, nullable=False)
    buy: Mapped[str] = mapped_column(String, nullable=False)
    equipment: Mapped[str] = mapped_column(String, nullable=False)
    top: Mapped[str] = mapped_column(String, nullable=False)
    bottom: Mapped[str] = mapped_column(String, nullable=False)
    stats: Mapped[str] = mapped_column(String, nullable=False)
    guess: Mapped[str] = mapped_column(String, nullable=False)
    guess_letter: Mapped[str] = mapped_column(String, nullable=False)
    guess_word: Mapped[str] = mapped_column(String, nullable=False)
    rps: Mapped[str] = mapped_column(String, nullable=False)
    help: Mapped[str] = mapped_column(String, nullable=False)

    def to_domain(self) -> CommandSettings:
        return CommandSettings(
            channel_name=self.channel_name,
            prefix=self.prefix,
            roll=self.roll,
            followage=self.followage,
            ask=self.ask,
            fight=self.fight,
            balance=self.balance,
            bonus=self.bonus,
            transfer=self.transfer,
            shop=self.shop,
            buy=self.buy,
            equipment=self.equipment,
            top=self.top,
            bottom=self.bottom,
            stats=self.stats,
            guess=self.guess,
            guess_letter=self.guess_letter,
            guess_word=self.guess_word,
            rps=self.rps,
            help=self.help,
        )
