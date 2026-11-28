from app.betting.domain.model.slot_emoji import SlotEmoji
from app.betting.domain.slot_emoji_repository import SlotEmojiRepository


class ReplaceSlotEmojisUseCase:
    def __init__(self, repository: SlotEmojiRepository):
        self._repository = repository

    def handle(self, channel_name: str, emojis: list[SlotEmoji]) -> list[SlotEmoji]:
        return self._repository.replace_for_channel(channel_name, emojis)
