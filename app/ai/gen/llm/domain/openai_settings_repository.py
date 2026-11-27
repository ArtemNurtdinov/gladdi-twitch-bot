from abc import ABC, abstractmethod

from app.ai.gen.llm.domain.model.openai_settings import OpenAISettings


class OpenAISettingsRepository(ABC):
    @abstractmethod
    def get_settings(self) -> OpenAISettings | None: ...

    @abstractmethod
    def save_settings(self, api_key: str, model: str, proxy_url: str | None) -> None: ...
