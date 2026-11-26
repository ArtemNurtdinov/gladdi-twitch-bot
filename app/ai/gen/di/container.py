from sqlalchemy.orm import Session

from app.ai.gen.conversation.domain.conversation_repository import ConversationRepository
from app.ai.gen.conversation.domain.conversation_service import ConversationService
from app.ai.gen.conversation.infrastructure.conversation_repository import ConversationRepositoryImpl
from app.ai.gen.llm.application.uow.chat_response_uow import ChatResponseUnitOfWorkFactory
from app.ai.gen.llm.application.usecase.generate_response_use_case import GenerateResponseUseCase
from app.ai.gen.llm.domain.openai_settings_repository import OpenAISettingsRepository
from app.ai.gen.llm.infrastructure.client.openai_chat_client import OpenAIChatClient
from app.ai.gen.llm.infrastructure.llm_repository import LLMRepositoryImpl
from app.ai.gen.llm.infrastructure.openai_settings_repository import OpenAISettingsRepositoryImpl
from app.ai.gen.llm.infrastructure.uow.chat_response_uow import SqlAlchemyChatResponseUnitOfWorkFactory
from app.ai.gen.prompt.domain.system_prompt_repository import SystemPromptRepository
from app.ai.gen.prompt.infrastructure.system_prompt_repository import SystemPromptRepositoryImpl
from app.ai.gen.prompt.prompt_service import PromptService
from app.ai.intent.application.usecases.get_intent_use_case import GetIntentFromTextUseCase
from app.ai.intent.data.intent_detector_client import IntentDetectorClientImpl
from app.ai.intent.infrastructure.intent_uow import SimpleIntentUnitOfWorkFactory
from app.common.infrastructure.db.db import db_ro_session, db_rw_session
from app.common.infrastructure.db.session_scoped_factory import SessionScopedFactory
from app.common.infrastructure.db.types import SessionFactory


class AIContainer:
    def __init__(
        self,
        session_factory_rw: SessionFactory,
        session_factory_ro: SessionFactory,
        openai_model: str,
        openai_proxy_url: str | None,
    ):
        self._session_factory_rw = session_factory_rw
        self._session_factory_ro = session_factory_ro
        self._chat_client = OpenAIChatClient(model=openai_model, proxy_url=openai_proxy_url)
        self.intent_detector = IntentDetectorClientImpl()
        self.prompt_service = PromptService()
        self.openai_settings_repository_factory = SessionScopedFactory(self._openai_settings_repository)
        self.llm_repository = LLMRepositoryImpl(self._chat_client)
        self.system_prompt_repository_factory = SessionScopedFactory(self._system_prompt_repository)
        self.conversation_service_factory = SessionScopedFactory(self._conversation_service)
        self.generate_response_use_case_factory = SessionScopedFactory(self._generate_response_use_case)
        self.get_intent_from_text_use_case_factory = SessionScopedFactory(self._get_intent_from_text_use_case)

    def _openai_settings_repository(self, session: Session) -> OpenAISettingsRepository:
        return OpenAISettingsRepositoryImpl(session)

    def _system_prompt_repository(self, session: Session) -> SystemPromptRepository:
        return SystemPromptRepositoryImpl(session)

    def _conversation_repository(self, session: Session) -> ConversationRepository:
        return ConversationRepositoryImpl(session)

    def _conversation_service(self, session: Session) -> ConversationService:
        conversation_repository = self._conversation_repository(session)
        return ConversationService(conversation_repository)

    def _get_intent_from_text_use_case(self, session: Session) -> GetIntentFromTextUseCase:
        intent_uow_factory = SimpleIntentUnitOfWorkFactory(
            self.intent_detector,
            self.llm_repository,
            self._session_factory_ro,
            self.openai_settings_repository_factory,
        )
        return GetIntentFromTextUseCase(intent_uow_factory)

    def chat_response_uow_factory(self) -> ChatResponseUnitOfWorkFactory:
        return SqlAlchemyChatResponseUnitOfWorkFactory(
            session_factory_rw=db_rw_session,
            session_factory_ro=db_ro_session,
            conversation_service_factory=self.conversation_service_factory,
            system_prompt_repository_factory=self.system_prompt_repository_factory,
            openai_settings_repository_factory=self.openai_settings_repository_factory,
        )

    def _generate_response_use_case(self, session: Session) -> GenerateResponseUseCase:
        chat_response_uow_factory = self.chat_response_uow_factory()
        return GenerateResponseUseCase(chat_response_uow_factory, self.llm_repository)
