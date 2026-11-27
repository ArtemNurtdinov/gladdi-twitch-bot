from pydantic import BaseModel, Field


class TwitchCredentialsStatusResponse(BaseModel):
    configured: bool = Field(..., description="Сохранены ли клиент и секрет Twitch")


class TwitchCredentialsUpdate(BaseModel):
    client_id: str = Field(..., min_length=1, description="Client ID приложения Twitch")
    client_secret: str = Field(..., min_length=1, description="Client Secret приложения Twitch")
