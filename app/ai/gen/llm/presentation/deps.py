from fastapi import Depends
from sqlalchemy.orm import Session

from app.ai.gen.llm.application.usecase.get_openai_key_status_use_case import GetOpenAIKeyStatusUseCase
from app.ai.gen.llm.application.usecase.save_openai_key_use_case import SaveOpenAIKeyUseCase
from app.ai.gen.llm.infrastructure.openai_settings_repository import OpenAISettingsRepositoryImpl
from app.common.infrastructure.db.db import get_db_ro, get_db_rw


def get_openai_key_status_use_case(db: Session = Depends(get_db_ro)) -> GetOpenAIKeyStatusUseCase:
    return GetOpenAIKeyStatusUseCase(OpenAISettingsRepositoryImpl(db))


def get_save_openai_key_use_case(db: Session = Depends(get_db_rw)) -> SaveOpenAIKeyUseCase:
    return SaveOpenAIKeyUseCase(OpenAISettingsRepositoryImpl(db))
