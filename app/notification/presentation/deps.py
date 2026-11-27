from fastapi import Depends
from sqlalchemy.orm import Session

from app.common.infrastructure.db.db import get_db_ro, get_db_rw
from app.notification.application.usecase.get_telegram_settings_status_use_case import GetTelegramSettingsStatusUseCase
from app.notification.application.usecase.save_telegram_settings_use_case import SaveTelegramSettingsUseCase
from app.notification.infrastructure.telegram_settings_repository import TelegramSettingsRepositoryImpl


def get_telegram_settings_status_use_case(db: Session = Depends(get_db_ro)) -> GetTelegramSettingsStatusUseCase:
    return GetTelegramSettingsStatusUseCase(TelegramSettingsRepositoryImpl(db))


def get_save_telegram_settings_use_case(db: Session = Depends(get_db_rw)) -> SaveTelegramSettingsUseCase:
    return SaveTelegramSettingsUseCase(TelegramSettingsRepositoryImpl(db))
