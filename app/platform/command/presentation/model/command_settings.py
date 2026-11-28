from pydantic import BaseModel, Field, model_validator


def _command_word(value: str) -> str:
    stripped = value.strip()
    if not stripped or any(character.isspace() for character in stripped):
        raise ValueError("Название команды не должно быть пустым или содержать пробелы")
    return stripped


class CommandSettingsBody(BaseModel):
    prefix: str = Field(..., min_length=1)
    roll: str
    followage: str
    ask: str
    fight: str
    balance: str
    bonus: str
    transfer: str
    shop: str
    buy: str
    equipment: str
    top: str
    bottom: str
    stats: str
    guess: str
    guess_letter: str
    guess_word: str
    rps: str
    help: str

    @model_validator(mode="before")
    @classmethod
    def normalize_words(cls, value: object) -> object:
        if not isinstance(value, dict):
            return value
        normalized = dict(value)
        for field in (
            "prefix",
            "roll",
            "followage",
            "ask",
            "fight",
            "balance",
            "bonus",
            "transfer",
            "shop",
            "buy",
            "equipment",
            "top",
            "bottom",
            "stats",
            "guess",
            "guess_letter",
            "guess_word",
            "rps",
            "help",
        ):
            if field in normalized and isinstance(normalized[field], str):
                normalized[field] = _command_word(normalized[field])
        return normalized

    @model_validator(mode="after")
    def unique_names(self) -> "CommandSettingsBody":
        names = [
            self.roll,
            self.followage,
            self.ask,
            self.fight,
            self.balance,
            self.bonus,
            self.transfer,
            self.shop,
            self.buy,
            self.equipment,
            self.top,
            self.bottom,
            self.stats,
            self.guess,
            self.guess_letter,
            self.guess_word,
            self.rps,
            self.help,
        ]
        folded = [name.casefold() for name in names]
        if len(folded) != len(set(folded)):
            raise ValueError("Названия команд не должны повторяться")
        return self
