from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.platform.auth.domain.model.twitch_credentials import TwitchCredentials
from app.platform.auth.domain.twitch_credentials_repository import TwitchCredentialsRepository
from app.platform.auth.infrastructure.db.twitch_credentials import TwitchCredentialsRow

_CREDENTIALS_ROW_ID = 1


class TwitchCredentialsRepositoryImpl(TwitchCredentialsRepository):
    def __init__(self, session: Session):
        self._session = session

    def get_credentials(self) -> TwitchCredentials | None:
        row: TwitchCredentialsRow | None = self._session.execute(
            select(TwitchCredentialsRow).where(TwitchCredentialsRow.id == _CREDENTIALS_ROW_ID)
        ).scalar_one_or_none()
        if row is None:
            return None
        return row.to_domain()

    def save_credentials(self, client_id: str, client_secret: str) -> None:
        row: TwitchCredentialsRow | None = self._session.execute(
            select(TwitchCredentialsRow).where(TwitchCredentialsRow.id == _CREDENTIALS_ROW_ID)
        ).scalar_one_or_none()
        updated_at = datetime.now(UTC)
        if row:
            row.client_id = client_id
            row.client_secret = client_secret
            row.updated_at = updated_at
            return
        self._session.add(
            TwitchCredentialsRow(id=_CREDENTIALS_ROW_ID, client_id=client_id, client_secret=client_secret, updated_at=updated_at)
        )
