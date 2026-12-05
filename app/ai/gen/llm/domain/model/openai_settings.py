from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class OpenAISettings:
    channel_name: str
    api_key: str
    model: str | None
    proxy_url: str | None
    updated_at: datetime
