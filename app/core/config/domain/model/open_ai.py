from dataclasses import dataclass


@dataclass(frozen=True)
class OpenAIConfig:
    model: str | None
    proxy_url: str | None = None
