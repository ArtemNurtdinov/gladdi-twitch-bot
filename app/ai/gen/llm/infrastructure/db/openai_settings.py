from datetime import UTC, datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.ai.gen.llm.domain.model.openai_settings import OpenAISettings
from app.common.infrastructure.db.db import Base


class OpenAISettingsRow(Base):
    __tablename__ = "openai_settings"

    channel_name: Mapped[str] = mapped_column(String, primary_key=True)
    api_key: Mapped[str] = mapped_column(Text, nullable=False)
    model: Mapped[str | None] = mapped_column(Text, nullable=True)
    proxy_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    def to_domain(self) -> OpenAISettings:
        return OpenAISettings(
            channel_name=self.channel_name,
            api_key=str(self.api_key),
            model=str(self.model) if self.model else None,
            proxy_url=str(self.proxy_url) if self.proxy_url else None,
            updated_at=self.updated_at,
        )
