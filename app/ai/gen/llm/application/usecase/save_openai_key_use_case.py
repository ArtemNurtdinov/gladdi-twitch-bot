from app.ai.gen.llm.application.usecase.get_openai_key_status_use_case import OpenAIKeyStatus
from app.ai.gen.llm.domain.exceptions.llm_exceptions import LLMClientError
from app.ai.gen.llm.domain.openai_settings_repository import OpenAISettingsRepository


class SaveOpenAIKeyUseCase:
    def __init__(self, repository: OpenAISettingsRepository):
        self._repository = repository

    def handle(self, channel_name: str, api_key: str | None, model: str, proxy_url: str | None) -> OpenAIKeyStatus:
        normalized_key = api_key.strip() if api_key and api_key.strip() else None
        if normalized_key is None:
            current = self._repository.get_by_channel(channel_name)
            if current is None or not current.api_key:
                raise LLMClientError("Ключ ChatGPT не задан")
            normalized_key = current.api_key
        normalized_model = model.strip()
        normalized_proxy = proxy_url.strip() if proxy_url and proxy_url.strip() else None
        self._repository.save_settings(channel_name, normalized_key, normalized_model, normalized_proxy)
        return OpenAIKeyStatus(configured=True, model=normalized_model, proxy_url=normalized_proxy)
