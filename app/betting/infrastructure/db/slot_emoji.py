from decimal import Decimal

from sqlalchemy import Enum, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.betting.domain.model.rarity import RarityLevel
from app.betting.domain.model.slot_emoji import SlotEmoji
from app.common.infrastructure.db.db import Base


class SlotEmojiRow(Base):
    __tablename__ = "slot_emoji"

    __table_args__ = (UniqueConstraint("channel_name", "name", name="uq_slot_emoji_channel_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    channel_name: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric(12, 6), nullable=False)
    rarity: Mapped[RarityLevel] = mapped_column(Enum(RarityLevel, name="slot_emoji_rarity"), nullable=False)

    def to_domain(self) -> SlotEmoji:
        return SlotEmoji(channel_name=self.channel_name, name=self.name, weight=float(self.weight), rarity=self.rarity)
