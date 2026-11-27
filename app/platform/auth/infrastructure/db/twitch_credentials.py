from datetime import UTC, datetime

from sqlalchemy import DateTime, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.common.infrastructure.db.db import Base
from app.platform.auth.domain.model.twitch_credentials import TwitchCredentials


class TwitchCredentialsRow(Base):
    __tablename__ = "twitch_credentials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[str] = mapped_column(Text, nullable=False)
    client_secret: Mapped[str] = mapped_column(Text, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    def to_domain(self) -> TwitchCredentials:
        return TwitchCredentials(client_id=str(self.client_id), client_secret=str(self.client_secret), updated_at=self.updated_at)
