from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth.application.model.user import UserDTO
from app.auth.presentation.auth_routes import get_admin_user
from app.betting.application.usecase.get_slot_emojis_use_case import GetSlotEmojisUseCase
from app.betting.application.usecase.replace_slot_emojis_use_case import ReplaceSlotEmojisUseCase
from app.betting.domain.model.slot_emoji import SlotEmoji
from app.betting.presentation.deps import get_replace_slot_emojis_use_case, get_slot_emojis_use_case
from app.betting.presentation.model.slot_emoji import SlotEmojiItem, SlotEmojiListResponse, SlotEmojiListUpdate

admin_router = APIRouter()


def _channel_name(channel_name: str) -> str:
    stripped = channel_name.strip()
    if not stripped:
        raise HTTPException(status_code=400, detail="Имя канала не задано")
    return stripped


def _to_response(emojis: list[SlotEmoji]) -> SlotEmojiListResponse:
    items = [
        SlotEmojiItem.model_construct(name=emoji.name, weight=Decimal(str(emoji.weight)), rarity=emoji.rarity) for emoji in emojis
    ]
    return SlotEmojiListResponse.model_construct(emojis=items)


@admin_router.get("/slot-emojis", response_model=SlotEmojiListResponse, summary="Получить смайлики слота")
async def get_slot_emojis(
    channel_name: str = Query(..., description="Имя канала"),
    current_user: UserDTO = Depends(get_admin_user),
    use_case: GetSlotEmojisUseCase = Depends(get_slot_emojis_use_case),
) -> SlotEmojiListResponse:
    return _to_response(use_case.handle(_channel_name(channel_name)))


@admin_router.put("/slot-emojis", response_model=SlotEmojiListResponse, summary="Сохранить смайлики слота")
async def replace_slot_emojis(
    body: SlotEmojiListUpdate,
    channel_name: str = Query(..., description="Имя канала"),
    current_user: UserDTO = Depends(get_admin_user),
    use_case: ReplaceSlotEmojisUseCase = Depends(get_replace_slot_emojis_use_case),
) -> SlotEmojiListResponse:
    channel = _channel_name(channel_name)
    emojis = [SlotEmoji(channel_name=channel, name=item.name, weight=float(item.weight), rarity=item.rarity) for item in body.emojis]
    return _to_response(use_case.handle(channel, emojis))
