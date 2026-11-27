from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class TwitchCredentials:
    client_id: str
    client_secret: str
    updated_at: datetime
