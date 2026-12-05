from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth.application.model.user import UserDTO
from app.auth.presentation.auth_routes import get_admin_user
from app.bot.bot_manager import BotManager
from app.bot.presentation.deps import get_bot_manager
from app.platform.auth.application.usecase.get_twitch_credentials_status_use_case import GetTwitchCredentialsStatusUseCase
from app.platform.auth.application.usecase.save_twitch_credentials_use_case import SaveTwitchCredentialsUseCase
from app.platform.auth.platform_auth import PlatformAuth
from app.platform.auth.presentation.deps import get_save_twitch_credentials_use_case, get_twitch_credentials_status_use_case
from app.platform.auth.presentation.model.twitch_credentials import TwitchCredentialsStatusResponse, TwitchCredentialsUpdate
from app.platform.di.container import PlatformContainer
from app.platform.presentation.deps import get_platform_container

admin_router = APIRouter()


def get_platform_auth(platform_container: PlatformContainer = Depends(get_platform_container)) -> PlatformAuth:
    return platform_container.platform_auth


def _channel_name(channel_name: str) -> str:
    stripped = channel_name.strip()
    if not stripped:
        raise HTTPException(status_code=400, detail="Имя канала не задано")
    return stripped


@admin_router.get("/twitch-credentials", response_model=TwitchCredentialsStatusResponse, summary="Проверить, задан ли клиент Twitch")
async def get_twitch_credentials_status(
    channel_name: str = Query(..., description="Имя канала"),
    current_user: UserDTO = Depends(get_admin_user),
    use_case: GetTwitchCredentialsStatusUseCase = Depends(get_twitch_credentials_status_use_case),
) -> TwitchCredentialsStatusResponse:
    return TwitchCredentialsStatusResponse(configured=use_case.handle(_channel_name(channel_name)))


@admin_router.put("/twitch-credentials", response_model=TwitchCredentialsStatusResponse, summary="Сохранить клиент и секрет Twitch")
async def save_twitch_credentials(
    body: TwitchCredentialsUpdate,
    channel_name: str = Query(..., description="Имя канала"),
    current_user: UserDTO = Depends(get_admin_user),
    use_case: SaveTwitchCredentialsUseCase = Depends(get_save_twitch_credentials_use_case),
    platform_auth: PlatformAuth = Depends(get_platform_auth),
    bot_manager: BotManager = Depends(get_bot_manager),
) -> TwitchCredentialsStatusResponse:
    channel = _channel_name(channel_name)
    use_case.handle(channel, body.client_id, body.client_secret)
    if bot_manager.get_status().channel_name == channel:
        platform_auth.set_credentials(body.client_id.strip(), body.client_secret.strip())
    return TwitchCredentialsStatusResponse(configured=True)
