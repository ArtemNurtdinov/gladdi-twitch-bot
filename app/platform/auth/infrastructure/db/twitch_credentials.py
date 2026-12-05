from datetime import UTC, datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.common.infrastructure.db.db import Base
from app.platform.auth.domain.model.twitch_credentials import TwitchCredentials


class TwitchCredentialsRow(Base):
    __tablename__ = "twitch_credentials"

    channel_name: Mapped[str] = mapped_column(String, primary_key=True)
    client_id: Mapped[str] = mapped_column(Text, nullable=False)
    client_secret: Mapped[str] = mapped_column(Text, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    def to_domain(self) -> TwitchCredentials:
        return TwitchCredentials(
            channel_name=self.channel_name,
            client_id=str(self.client_id),
            client_secret=str(self.client_secret),
            updated_at=self.updated_at,
        )
