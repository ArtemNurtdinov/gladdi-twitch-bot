from pydantic import BaseModel, Field


class OpenAIKeyStatusResponse(BaseModel):
    configured: bool = Field(..., description="Сохранён ли ключ ChatGPT")
    model: str | None = Field(None, description="Выбранная модель ChatGPT")
    proxy_url: str | None = Field(None, description="Прокси для ChatGPT, если задан")


class OpenAIKeyUpdate(BaseModel):
    api_key: str | None = Field(None, description="Новый ключ OpenAI API. Пустое значение оставляет сохранённый ключ")
    model: str = Field(..., min_length=1, description="Имя модели ChatGPT")
    proxy_url: str | None = Field(None, description="Прокси для ChatGPT. Пустое значение — прямой доступ")
