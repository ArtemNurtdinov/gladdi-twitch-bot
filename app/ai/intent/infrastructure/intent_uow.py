from __future__ import annotations

from contextlib import contextmanager

from app.ai.gen.llm.domain.llm_repository import LLMRepository
from app.ai.gen.llm.domain.model.openai_settings import OpenAISettings
from app.ai.gen.llm.domain.openai_settings_repository import OpenAISettingsRepository
from app.ai.intent.application.uow.intent_uow import IntentUnitOfWork, IntentUnitOfWorkFactory
from app.ai.intent.domain.intent_detector import IntentDetectorClient
from app.common.infrastructure.db.session_scoped_factory import SessionScopedFactory
from app.common.infrastructure.db.types import SessionFactory


class SimpleIntentUnitOfWork(IntentUnitOfWork):
    def __init__(
        self,
        intent_detector: IntentDetectorClient,
        llm_repository: LLMRepository,
        session_factory: SessionFactory,
        openai_settings_repository_factory: SessionScopedFactory[OpenAISettingsRepository],
    ):
        self._intent_detector = intent_detector
        self._llm_repository = llm_repository
        self._session_factory = session_factory
        self._openai_settings_repository_factory = openai_settings_repository_factory

    @property
    def intent_detector(self) -> IntentDetectorClient:
        return self._intent_detector

    @property
    def llm_repository(self) -> LLMRepository:
        return self._llm_repository

    def get_openai_settings(self, channel_name: str) -> OpenAISettings | None:
        with self._session_factory() as session:
            return self._openai_settings_repository_factory.get(session).get_by_channel(channel_name)

    def commit(self) -> None:
        return None

    def rollback(self) -> None:
        return None


class SimpleIntentUnitOfWorkFactory(IntentUnitOfWorkFactory):
    def __init__(
        self,
        intent_detector: IntentDetectorClient,
        llm_repository: LLMRepository,
        session_factory: SessionFactory,
        openai_settings_repository_factory: SessionScopedFactory[OpenAISettingsRepository],
    ):
        self._intent_detector = intent_detector
        self._llm_repository = llm_repository
        self._session_factory = session_factory
        self._openai_settings_repository_factory = openai_settings_repository_factory

    def create(self, read_only: bool = False):
        @contextmanager
        def _ctx():
            yield SimpleIntentUnitOfWork(
                self._intent_detector,
                self._llm_repository,
                self._session_factory,
                self._openai_settings_repository_factory,
            )

        return _ctx()
