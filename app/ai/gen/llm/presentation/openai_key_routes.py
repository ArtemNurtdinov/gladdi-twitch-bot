from fastapi import APIRouter, Depends, HTTPException, Query

from app.ai.gen.llm.application.usecase.get_openai_key_status_use_case import GetOpenAIKeyStatusUseCase
from app.ai.gen.llm.application.usecase.save_openai_key_use_case import SaveOpenAIKeyUseCase
from app.ai.gen.llm.domain.exceptions.llm_exceptions import LLMClientError
from app.ai.gen.llm.presentation.deps import get_openai_key_status_use_case, get_save_openai_key_use_case
from app.ai.gen.llm.presentation.model.openai_key import OpenAIKeyStatusResponse, OpenAIKeyUpdate
from app.auth.application.model.user import UserDTO
from app.auth.presentation.auth_routes import get_admin_user

admin_router = APIRouter()


def _channel_name(channel_name: str) -> str:
    stripped = channel_name.strip()
    if not stripped:
        raise HTTPException(status_code=400, detail="Имя канала не задано")
    return stripped


@admin_router.get("/openai-key", response_model=OpenAIKeyStatusResponse, summary="Получить настройки ChatGPT")
async def get_openai_key_status(
    channel_name: str = Query(..., description="Имя канала"),
    current_user: UserDTO = Depends(get_admin_user),
    use_case: GetOpenAIKeyStatusUseCase = Depends(get_openai_key_status_use_case),
) -> OpenAIKeyStatusResponse:
    status = use_case.handle(_channel_name(channel_name))
    return OpenAIKeyStatusResponse(configured=status.configured, model=status.model, proxy_url=status.proxy_url)


@admin_router.put("/openai-key", response_model=OpenAIKeyStatusResponse, summary="Сохранить ключ, модель и прокси ChatGPT")
async def save_openai_key(
    body: OpenAIKeyUpdate,
    channel_name: str = Query(..., description="Имя канала"),
    current_user: UserDTO = Depends(get_admin_user),
    use_case: SaveOpenAIKeyUseCase = Depends(get_save_openai_key_use_case),
) -> OpenAIKeyStatusResponse:
    try:
        status = use_case.handle(_channel_name(channel_name), body.api_key, body.model, body.proxy_url)
    except LLMClientError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return OpenAIKeyStatusResponse(configured=status.configured, model=status.model, proxy_url=status.proxy_url)
