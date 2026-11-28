from typing import Protocol

from app.betting.domain.model.slot_emoji import SlotEmoji


class SlotEmojiRepository(Protocol):
    def list_by_channel(self, channel_name: str) -> list[SlotEmoji]: ...

    def replace_for_channel(self, channel_name: str, emojis: list[SlotEmoji]) -> list[SlotEmoji]: ...
