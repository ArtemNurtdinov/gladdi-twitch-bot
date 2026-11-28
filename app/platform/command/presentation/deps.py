from fastapi import Depends
from sqlalchemy.orm import Session

from app.common.infrastructure.db.db import get_db_ro, get_db_rw
from app.platform.command.application.usecase.get_command_settings_use_case import GetCommandSettingsUseCase
from app.platform.command.application.usecase.save_command_settings_use_case import SaveCommandSettingsUseCase
from app.platform.command.infrastructure.command_settings_repository import CommandSettingsRepositoryImpl


def get_command_settings_use_case(db: Session = Depends(get_db_ro)) -> GetCommandSettingsUseCase:
    return GetCommandSettingsUseCase(CommandSettingsRepositoryImpl(db))


def get_save_command_settings_use_case(db: Session = Depends(get_db_rw)) -> SaveCommandSettingsUseCase:
    return SaveCommandSettingsUseCase(CommandSettingsRepositoryImpl(db))
