from dataclasses import dataclass

from app.ai.gen.llm.domain.openai_settings_repository import OpenAISettingsRepository


@dataclass(frozen=True)
class OpenAIKeyStatus:
    configured: bool
    model: str | None
    proxy_url: str | None


class GetOpenAIKeyStatusUseCase:
    def __init__(self, repository: OpenAISettingsRepository):
        self._repository = repository

    def handle(self, channel_name: str) -> OpenAIKeyStatus:
        settings = self._repository.get_by_channel(channel_name)
        if settings is None:
            return OpenAIKeyStatus(configured=False, model=None, proxy_url=None)
        return OpenAIKeyStatus(
            configured=bool(settings.api_key),
            model=settings.model,
            proxy_url=settings.proxy_url,
        )
