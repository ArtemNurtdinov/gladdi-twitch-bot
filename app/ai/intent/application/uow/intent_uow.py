from __future__ import annotations

from typing import Protocol

from app.ai.gen.llm.domain.llm_repository import LLMRepository
from app.ai.gen.llm.domain.model.openai_settings import OpenAISettings
from app.ai.intent.domain.intent_detector import IntentDetectorClient
from app.common.application.unit_of_work import UnitOfWork, UnitOfWorkFactory


class IntentUnitOfWork(UnitOfWork, Protocol):
    @property
    def intent_detector(self) -> IntentDetectorClient: ...

    @property
    def llm_repository(self) -> LLMRepository: ...

    def get_openai_settings(self, channel_name: str) -> OpenAISettings | None: ...


class IntentUnitOfWorkFactory(UnitOfWorkFactory[IntentUnitOfWork], Protocol):
    pass
