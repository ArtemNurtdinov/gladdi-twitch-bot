from pydantic import BaseModel, Field


class OpenAIKeyStatusResponse(BaseModel):
    configured: bool = Field(..., description="Сохранён ли ключ ChatGPT")


class OpenAIKeyUpdate(BaseModel):
    api_key: str = Field(..., min_length=1, description="Ключ OpenAI API")
