from fastapi import Depends
from sqlalchemy.orm import Session

from app.betting.application.usecase.get_slot_emojis_use_case import GetSlotEmojisUseCase
from app.betting.application.usecase.replace_slot_emojis_use_case import ReplaceSlotEmojisUseCase
from app.betting.infrastructure.slot_emoji_repository import SlotEmojiRepositoryImpl
from app.common.infrastructure.db.db import get_db_ro, get_db_rw


def get_slot_emojis_use_case(db: Session = Depends(get_db_ro)) -> GetSlotEmojisUseCase:
    return GetSlotEmojisUseCase(SlotEmojiRepositoryImpl(db))


def get_replace_slot_emojis_use_case(db: Session = Depends(get_db_rw)) -> ReplaceSlotEmojisUseCase:
    return ReplaceSlotEmojisUseCase(SlotEmojiRepositoryImpl(db))
