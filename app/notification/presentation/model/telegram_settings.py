from pydantic import BaseModel, Field


class TelegramSettingsStatusResponse(BaseModel):
    configured: bool = Field(..., description="Сохранён ли токен Telegram-бота")
    group_id: int | None = Field(None, description="Идентификатор группы Telegram")
    proxy_url: str | None = Field(None, description="Прокси для Telegram, если задан")


class TelegramSettingsUpdate(BaseModel):
    bot_token: str | None = Field(None, description="Токен Telegram-бота. Пустое значение оставляет сохранённый токен")
    group_id: int | None = Field(None, description="Идентификатор группы. Может быть отрицательным")
    proxy_url: str | None = Field(None, description="Прокси для Telegram. Пустое значение — прямой доступ")
