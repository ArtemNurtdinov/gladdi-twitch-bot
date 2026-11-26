from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class OpenAISettings:
    api_key: str
    updated_at: datetime
