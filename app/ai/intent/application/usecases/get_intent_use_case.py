from app.ai.gen.llm.domain.exceptions.llm_exceptions import LLMClientError
from app.ai.intent.application.uow.intent_uow import IntentUnitOfWorkFactory
from app.ai.intent.domain.models import Intent


class GetIntentFromTextUseCase:
    def __init__(self, intent_uow_factory: IntentUnitOfWorkFactory):
        self._intent_uow_factory = intent_uow_factory

    async def get_intent_from_text(self, text: str, channel_name: str) -> Intent:
        with self._intent_uow_factory.create(read_only=True) as uow:
            detected_intent = uow.intent_detector.extract_intent_from_text(text)
            if detected_intent not in (Intent.HELLO, Intent.DANKAR_CUT, Intent.JACKBOX):
                return detected_intent
            settings = uow.get_openai_settings(channel_name)
            if settings is None or not settings.api_key:
                raise LLMClientError("Ключ ChatGPT не задан")
            if not settings.model:
                raise LLMClientError("Модель ChatGPT не задана")
            llm_repository = uow.llm_repository
            detector = uow.intent_detector
        return await detector.validate_intent_via_llm(detected_intent, text, llm_repository, settings)
