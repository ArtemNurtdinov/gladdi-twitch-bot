from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class TwitchCredentials:
    channel_name: str
    client_id: str
    client_secret: str
    updated_at: datetime
