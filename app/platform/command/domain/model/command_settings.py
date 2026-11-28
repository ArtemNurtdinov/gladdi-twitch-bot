from dataclasses import dataclass, replace


@dataclass(frozen=True)
class CommandSettings:
    channel_name: str | None
    prefix: str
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

    @staticmethod
    def defaults() -> "CommandSettings":
        return CommandSettings(
            channel_name=None,
            prefix="!",
            roll="ставка",
            followage="followage",
            ask="gladdi",
            fight="битва",
            balance="баланс",
            bonus="бонус",
            transfer="перевод",
            shop="магазин",
            buy="купить",
            equipment="экипировка",
            top="топ",
            bottom="бомжи",
            stats="стата",
            guess="угадай",
            guess_letter="буква",
            guess_word="слово",
            rps="кнб",
            help="команды",
        )

    def for_channel(self, channel_name: str) -> "CommandSettings":
        return replace(self, channel_name=channel_name)

    def names(self) -> dict[str, str]:
        return {
            "roll": self.roll,
            "followage": self.followage,
            "ask": self.ask,
            "fight": self.fight,
            "balance": self.balance,
            "bonus": self.bonus,
            "transfer": self.transfer,
            "shop": self.shop,
            "buy": self.buy,
            "equipment": self.equipment,
            "top": self.top,
            "bottom": self.bottom,
            "stats": self.stats,
            "guess": self.guess,
            "guess_letter": self.guess_letter,
            "guess_word": self.guess_word,
            "rps": self.rps,
            "help": self.help,
        }

    def key_for(self, spoken_name: str) -> str | None:
        folded = spoken_name.casefold()
        for key, name in self.names().items():
            if name.casefold() == folded:
                return key
        return None

    def help_names(self) -> set[str]:
        return {
            self.balance,
            self.bonus,
            self.roll,
            self.transfer,
            self.shop,
            self.buy,
            self.equipment,
            self.top,
            self.bottom,
            self.stats,
            self.fight,
            self.ask,
            self.followage,
        }
