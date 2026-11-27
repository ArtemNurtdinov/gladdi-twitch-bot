from fastapi import Depends
from sqlalchemy.orm import Session

from app.common.infrastructure.db.db import get_db_ro, get_db_rw
from app.platform.auth.application.usecase.get_twitch_credentials_status_use_case import GetTwitchCredentialsStatusUseCase
from app.platform.auth.application.usecase.get_twitch_credentials_use_case import GetTwitchCredentialsUseCase
from app.platform.auth.application.usecase.save_twitch_credentials_use_case import SaveTwitchCredentialsUseCase
from app.platform.auth.infrastructure.twitch_credentials_repository import TwitchCredentialsRepositoryImpl


def get_twitch_credentials_status_use_case(db: Session = Depends(get_db_ro)) -> GetTwitchCredentialsStatusUseCase:
    return GetTwitchCredentialsStatusUseCase(TwitchCredentialsRepositoryImpl(db))


def get_save_twitch_credentials_use_case(db: Session = Depends(get_db_rw)) -> SaveTwitchCredentialsUseCase:
    return SaveTwitchCredentialsUseCase(TwitchCredentialsRepositoryImpl(db))


def get_twitch_credentials_use_case(db: Session = Depends(get_db_ro)) -> GetTwitchCredentialsUseCase:
    return GetTwitchCredentialsUseCase(TwitchCredentialsRepositoryImpl(db))
