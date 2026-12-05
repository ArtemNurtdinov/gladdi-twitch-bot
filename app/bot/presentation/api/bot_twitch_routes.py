from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, HTTPException

from app.bot.bot_manager import BotManager
from app.bot.presentation.api.model.request.start_bot import StartBotRequest
from app.bot.presentation.api.model.response.action import BotActionResultResponse
from app.bot.presentation.api.model.response.start_bot import AuthStartResponse
from app.bot.presentation.deps import get_bot_manager
from app.core.config.domain.model.configuration import Config
from app.platform.auth.application.usecase.get_twitch_credentials_use_case import GetTwitchCredentialsUseCase
from app.platform.auth.presentation.deps import get_twitch_credentials_use_case
from app.platform.auth.twitch_redirect import twitch_oauth_redirect_url
from app.platform.di.container import PlatformContainer
from app.platform.presentation.deps import get_platform_container
from app.presentation.deps import get_config

AUTH_URL = "https://id.twitch.tv/oauth2/authorize"
TOKEN_URL = "https://id.twitch.tv/oauth2/token"
_MISSING_TWITCH_CLIENT = "Клиент Twitch не задан"

PERMISSIONS_SCOPE = (
    "chat:read chat:edit "
    "user:read:follows "
    "moderator:read:followers moderator:manage:banned_users moderator:read:chatters "
    "user:read:chat user:write:chat user:bot channel:bot"
)

router = APIRouter()


@router.post("/start", summary="Начать авторизацию Twitch", response_model=AuthStartResponse)
async def start_authorization(
    request: StartBotRequest,
    config: Config = Depends(get_config),
    credentials_use_case: GetTwitchCredentialsUseCase = Depends(get_twitch_credentials_use_case),
) -> AuthStartResponse:
    channel_name = request.channel_name.strip()
    if not channel_name:
        raise HTTPException(status_code=400, detail="Не передан channel_name")
    credentials = credentials_use_case.handle(channel_name)
    if credentials is None:
        raise HTTPException(status_code=400, detail=_MISSING_TWITCH_CLIENT)
    redirect_url = twitch_oauth_redirect_url(config.application.port)
    params = {
        "client_id": credentials.client_id,
        "redirect_uri": redirect_url,
        "response_type": "code",
        "scope": PERMISSIONS_SCOPE,
        "state": channel_name,
    }
    auth_url = f"{AUTH_URL}?{urlencode(params)}"
    return AuthStartResponse(auth_url=auth_url, message="Откройте ссылку, авторизуйтесь — Twitch вернёт вас на redirect_uri")


@router.get(
    "/callback",
    summary="OAuth callback от Twitch: обменивает code и запускает бота",
    response_model=BotActionResultResponse,
)
async def oauth_callback(
    code: str | None = None,
    state: str | None = None,
    bot_manager: BotManager = Depends(get_bot_manager),
    config: Config = Depends(get_config),
    credentials_use_case: GetTwitchCredentialsUseCase = Depends(get_twitch_credentials_use_case),
    platform_container: PlatformContainer = Depends(get_platform_container),
) -> BotActionResultResponse:
    channel_name = state.strip() if state else ""
    if not channel_name:
        raise HTTPException(status_code=400, detail="Имя канала не задано")
    credentials = credentials_use_case.handle(channel_name)
    if credentials is None:
        raise HTTPException(status_code=400, detail=_MISSING_TWITCH_CLIENT)
    platform_container.platform_auth.set_credentials(credentials.client_id, credentials.client_secret)
    redirect_url = twitch_oauth_redirect_url(config.application.port)
    data = {
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": redirect_url,
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(TOKEN_URL, data=data)
    if response.status_code != 200:
        raise ValueError(f"Не удалось получить токены: {response.text}")
    tokens = response.json()
    access_token = tokens.get("access_token")
    refresh_token = tokens.get("refresh_token")

    if not access_token or not refresh_token:
        raise ValueError("Не удалось получить токены по переданному коду")

    platform_container.platform_auth.update_tokens(access_token, refresh_token)

    return await bot_manager.start_bot(channel_name=channel_name)


@router.post("/stop", summary="Остановить Twitch бота", response_model=BotActionResultResponse)
async def stop_bot(bot_manager: BotManager = Depends(get_bot_manager)) -> BotActionResultResponse:
    try:
        return await bot_manager.stop_bot()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка остановки бота: {e}")
