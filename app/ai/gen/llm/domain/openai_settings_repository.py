from abc import ABC, abstractmethod

from app.ai.gen.llm.domain.model.openai_settings import OpenAISettings


class OpenAISettingsRepository(ABC):
    @abstractmethod
    def get_by_channel(self, channel_name: str) -> OpenAISettings | None: ...

    @abstractmethod
    def save_settings(self, channel_name: str, api_key: str, model: str, proxy_url: str | None) -> None: ...
