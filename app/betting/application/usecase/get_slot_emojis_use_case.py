from app.betting.domain.model.slot_emoji import SlotEmoji
from app.betting.domain.slot_emoji_repository import SlotEmojiRepository


class GetSlotEmojisUseCase:
    def __init__(self, repository: SlotEmojiRepository):
        self._repository = repository

    def handle(self, channel_name: str) -> list[SlotEmoji]:
        return self._repository.list_by_channel(channel_name)
