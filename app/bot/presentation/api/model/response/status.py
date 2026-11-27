from pydantic import BaseModel, Field

from app.bot.domain.model.status import BotStatus


class BotStatusResponse(BaseModel):
    status: BotStatus = Field(..., description="Текущее состояние бота")
    channel_name: str | None = Field(None, description="Канал, на котором запущен бот")
    started_at: str | None = Field(None, description="Время запуска в ISO формате")
    last_error: str | None = Field(None, description="Последняя ошибка, если была")
