from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth.application.model.user import UserDTO
from app.auth.presentation.auth_routes import get_admin_user
from app.platform.command.application.command_settings_cache import CommandSettingsCache
from app.platform.command.application.usecase.get_command_settings_use_case import GetCommandSettingsUseCase
from app.platform.command.application.usecase.save_command_settings_use_case import SaveCommandSettingsUseCase
from app.platform.command.domain.model.command_settings import CommandSettings
from app.platform.command.presentation.deps import get_command_settings_use_case, get_save_command_settings_use_case
from app.platform.command.presentation.model.command_settings import CommandSettingsBody
from app.platform.di.container import PlatformContainer
from app.platform.presentation.deps import get_platform_container

admin_router = APIRouter()


def get_command_settings_cache(platform_container: PlatformContainer = Depends(get_platform_container)) -> CommandSettingsCache:
    return platform_container.command_settings_cache


def _channel_name(channel_name: str) -> str:
    stripped = channel_name.strip()
    if not stripped:
        raise HTTPException(status_code=400, detail="Имя канала не задано")
    return stripped


def _to_response(settings: CommandSettings) -> CommandSettingsBody:
    return CommandSettingsBody.model_construct(
        prefix=settings.prefix,
        roll=settings.roll,
        followage=settings.followage,
        ask=settings.ask,
        fight=settings.fight,
        balance=settings.balance,
        bonus=settings.bonus,
        transfer=settings.transfer,
        shop=settings.shop,
        buy=settings.buy,
        equipment=settings.equipment,
        top=settings.top,
        bottom=settings.bottom,
        stats=settings.stats,
        guess=settings.guess,
        guess_letter=settings.guess_letter,
        guess_word=settings.guess_word,
        rps=settings.rps,
        help=settings.help,
    )


@admin_router.get("/commands", response_model=CommandSettingsBody, summary="Получить названия команд")
async def get_command_settings(
    channel_name: str = Query(..., description="Имя канала"),
    current_user: UserDTO = Depends(get_admin_user),
    use_case: GetCommandSettingsUseCase = Depends(get_command_settings_use_case),
) -> CommandSettingsBody:
    return _to_response(use_case.handle(_channel_name(channel_name)))


@admin_router.put("/commands", response_model=CommandSettingsBody, summary="Сохранить названия команд")
async def save_command_settings(
    body: CommandSettingsBody,
    channel_name: str = Query(..., description="Имя канала"),
    current_user: UserDTO = Depends(get_admin_user),
    use_case: SaveCommandSettingsUseCase = Depends(get_save_command_settings_use_case),
    cache: CommandSettingsCache = Depends(get_command_settings_cache),
) -> CommandSettingsBody:
    channel = _channel_name(channel_name)
    settings = CommandSettings(
        channel_name=channel,
        prefix=body.prefix,
        roll=body.roll,
        followage=body.followage,
        ask=body.ask,
        fight=body.fight,
        balance=body.balance,
        bonus=body.bonus,
        transfer=body.transfer,
        shop=body.shop,
        buy=body.buy,
        equipment=body.equipment,
        top=body.top,
        bottom=body.bottom,
        stats=body.stats,
        guess=body.guess,
        guess_letter=body.guess_letter,
        guess_word=body.guess_word,
        rps=body.rps,
        help=body.help,
    )
    saved = use_case.handle(settings)
    cache.remember(saved)
    return _to_response(saved)
