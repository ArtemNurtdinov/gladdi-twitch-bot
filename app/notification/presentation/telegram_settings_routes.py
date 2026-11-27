from fastapi import APIRouter, Depends

from app.auth.application.model.user import UserDTO
from app.auth.presentation.auth_routes import get_admin_user
from app.notification.application.usecase.get_telegram_settings_status_use_case import GetTelegramSettingsStatusUseCase
from app.notification.application.usecase.save_telegram_settings_use_case import SaveTelegramSettingsUseCase
from app.notification.presentation.deps import get_save_telegram_settings_use_case, get_telegram_settings_status_use_case
from app.notification.presentation.model.telegram_settings import TelegramSettingsStatusResponse, TelegramSettingsUpdate

admin_router = APIRouter()


@admin_router.get("/settings", response_model=TelegramSettingsStatusResponse, summary="Получить настройки Telegram")
async def get_telegram_settings(
    current_user: UserDTO = Depends(get_admin_user),
    use_case: GetTelegramSettingsStatusUseCase = Depends(get_telegram_settings_status_use_case),
) -> TelegramSettingsStatusResponse:
    status = use_case.handle()
    return TelegramSettingsStatusResponse(configured=status.configured, group_id=status.group_id, proxy_url=status.proxy_url)


@admin_router.put("/settings", response_model=TelegramSettingsStatusResponse, summary="Сохранить настройки Telegram")
async def save_telegram_settings(
    body: TelegramSettingsUpdate,
    current_user: UserDTO = Depends(get_admin_user),
    use_case: SaveTelegramSettingsUseCase = Depends(get_save_telegram_settings_use_case),
) -> TelegramSettingsStatusResponse:
    fields = body.model_fields_set
    status = use_case.handle(
        body.bot_token,
        body.group_id,
        body.proxy_url,
        token_sent="bot_token" in fields,
        group_sent="group_id" in fields,
        proxy_sent="proxy_url" in fields,
    )
    return TelegramSettingsStatusResponse(configured=status.configured, group_id=status.group_id, proxy_url=status.proxy_url)
