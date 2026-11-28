class EmojiConfig:
    @classmethod
    def parse_slot_result(cls, slot_result: str) -> list[str]:
        return [emoji.strip() for emoji in slot_result.split("|")]

    @classmethod
    def format_slot_result(cls, emojis: list[str]) -> str:
        return " | ".join(emojis)
