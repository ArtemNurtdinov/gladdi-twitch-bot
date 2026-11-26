from app.ai.gen.llm.domain.openai_settings_repository import OpenAISettingsRepository


class GetOpenAIKeyStatusUseCase:
    def __init__(self, repository: OpenAISettingsRepository):
        self._repository = repository

    def handle(self) -> bool:
        settings = self._repository.get_settings()
        return settings is not None and bool(settings.api_key)
