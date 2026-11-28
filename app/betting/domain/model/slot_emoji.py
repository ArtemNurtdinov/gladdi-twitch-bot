from dataclasses import dataclass

from app.betting.domain.model.rarity import RarityLevel


@dataclass(frozen=True)
class SlotEmoji:
    channel_name: str
    name: str
    weight: float
    rarity: RarityLevel
