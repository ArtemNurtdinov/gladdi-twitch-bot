from app.ai.gen.llm.domain.openai_settings_repository import OpenAISettingsRepository


class SaveOpenAIKeyUseCase:
    def __init__(self, repository: OpenAISettingsRepository):
        self._repository = repository

    def handle(self, api_key: str) -> None:
        self._repository.save_api_key(api_key)
