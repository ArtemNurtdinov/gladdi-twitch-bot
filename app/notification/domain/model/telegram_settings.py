from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class TelegramSettings:
    channel_name: str
    bot_token: str | None
    group_id: int | None
    proxy_url: str | None
    updated_at: datetime
