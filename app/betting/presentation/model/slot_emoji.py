from decimal import Decimal

from pydantic import BaseModel, Field, field_validator, model_validator

from app.betting.domain.model.rarity import RarityLevel

_WEIGHT_SCALE = Decimal("0.000001")
_MAX_WEIGHT = Decimal("100")


class SlotEmojiItem(BaseModel):
    name: str
    weight: Decimal = Field(..., description="Относительный вес. Больше нуля, до 100")
    rarity: RarityLevel

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Имя смайлика не задано")
        return stripped

    @field_validator("weight", mode="before")
    @classmethod
    def parse_weight(cls, value: object) -> Decimal:
        try:
            weight = Decimal(str(value))
        except Exception as exc:
            raise ValueError("Вес должен быть числом") from exc
        if weight != weight.quantize(_WEIGHT_SCALE):
            raise ValueError("Вес может быть не больше 100")
        if weight <= 0:
            raise ValueError("Вес должен быть больше нуля")
        if weight >= _MAX_WEIGHT:
            raise ValueError("Вес слишком большой")
        return weight


class SlotEmojiListUpdate(BaseModel):
    emojis: list[SlotEmojiItem]

    @model_validator(mode="after")
    def unique_names(self) -> "SlotEmojiListUpdate":
        names = [item.name for item in self.emojis]
        if len(names) != len(set(names)):
            raise ValueError("Имена смайликов не должны повторяться")
        return self


class SlotEmojiListResponse(BaseModel):
    emojis: list[SlotEmojiItem]
