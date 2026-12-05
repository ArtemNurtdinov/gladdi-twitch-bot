from datetime import UTC, datetime

from sqlalchemy import BigInteger, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.common.infrastructure.db.db import Base
from app.notification.domain.model.telegram_settings import TelegramSettings


class TelegramSettingsRow(Base):
    __tablename__ = "telegram_settings"

    channel_name: Mapped[str] = mapped_column(String, primary_key=True)
    bot_token: Mapped[str | None] = mapped_column(Text, nullable=True)
    group_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    proxy_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    def to_domain(self) -> TelegramSettings:
        return TelegramSettings(
            channel_name=self.channel_name,
            bot_token=str(self.bot_token) if self.bot_token else None,
            group_id=int(self.group_id) if self.group_id is not None else None,
            proxy_url=str(self.proxy_url) if self.proxy_url else None,
            updated_at=self.updated_at,
        )
