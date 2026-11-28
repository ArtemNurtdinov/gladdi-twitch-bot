from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.betting.domain.model.slot_emoji import SlotEmoji
from app.betting.domain.slot_emoji_repository import SlotEmojiRepository
from app.betting.infrastructure.db.slot_emoji import SlotEmojiRow


class SlotEmojiRepositoryImpl(SlotEmojiRepository):
    def __init__(self, session: Session):
        self._session = session

    def list_by_channel(self, channel_name: str) -> list[SlotEmoji]:
        rows = self._session.execute(
            select(SlotEmojiRow).where(SlotEmojiRow.channel_name == channel_name).order_by(SlotEmojiRow.id)
        ).scalars().all()
        return [row.to_domain() for row in rows]

    def replace_for_channel(self, channel_name: str, emojis: list[SlotEmoji]) -> list[SlotEmoji]:
        self._session.execute(delete(SlotEmojiRow).where(SlotEmojiRow.channel_name == channel_name))
        for emoji in emojis:
            self._session.add(
                SlotEmojiRow(
                    channel_name=channel_name,
                    name=emoji.name,
                    weight=Decimal(str(emoji.weight)),
                    rarity=emoji.rarity,
                )
            )
        self._session.flush()
        return self.list_by_channel(channel_name)
