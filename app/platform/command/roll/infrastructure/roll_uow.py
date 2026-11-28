from __future__ import annotations

from sqlalchemy.orm import Session

from app.betting.application.betting_service import BettingService
from app.betting.domain.slot_emoji_repository import SlotEmojiRepository
from app.betting.infrastructure.slot_emoji_repository import SlotEmojiRepositoryImpl
from app.chat.application.usecase.chat_use_case import ChatUseCase
from app.common.infrastructure.db.session_scoped_factory import SessionScopedFactory
from app.common.infrastructure.db.types import SessionFactory
from app.common.infrastructure.sqlalchemy_uow import SqlAlchemyUnitOfWorkBase, SqlAlchemyUnitOfWorkFactory
from app.economy.domain.economy_policy import EconomyPolicy
from app.equipment.application.get_user_equipment_use_case import GetUserEquipmentUseCase
from app.platform.command.roll.application.roll_uow import RollUnitOfWork, RollUnitOfWorkFactory


class SqlAlchemyRollUnitOfWork(SqlAlchemyUnitOfWorkBase, RollUnitOfWork):
    def __init__(
        self,
        session: Session,
        economy_policy: EconomyPolicy,
        betting_service: BettingService,
        slot_emoji_repository: SlotEmojiRepository,
        get_user_equipment_use_case: GetUserEquipmentUseCase,
        chat_use_case: ChatUseCase,
        read_only: bool,
    ):
        super().__init__(session=session, read_only=read_only)
        self._economy_policy = economy_policy
        self._betting_service = betting_service
        self._slot_emoji_repository = slot_emoji_repository
        self._get_user_equipment_use_case = get_user_equipment_use_case
        self._chat_use_case = chat_use_case

    @property
    def economy_policy(self) -> EconomyPolicy:
        return self._economy_policy

    @property
    def betting_service(self) -> BettingService:
        return self._betting_service

    @property
    def slot_emoji_repository(self) -> SlotEmojiRepository:
        return self._slot_emoji_repository

    @property
    def get_user_equipment_use_case(self) -> GetUserEquipmentUseCase:
        return self._get_user_equipment_use_case

    @property
    def chat_use_case(self) -> ChatUseCase:
        return self._chat_use_case


class SqlAlchemyRollUnitOfWorkFactory(SqlAlchemyUnitOfWorkFactory[RollUnitOfWork], RollUnitOfWorkFactory):
    def __init__(
        self,
        session_factory_rw: SessionFactory,
        session_factory_ro: SessionFactory,
        economy_policy_factory: SessionScopedFactory[EconomyPolicy],
        betting_service_factory: SessionScopedFactory[BettingService],
        get_user_equipment_use_case: GetUserEquipmentUseCase,
        chat_use_case: ChatUseCase,
    ):
        super().__init__(
            session_factory_rw=session_factory_rw,
            session_factory_ro=session_factory_ro,
            builder=self._build_uow,
        )
        self._economy_policy_factory = economy_policy_factory
        self._betting_service_factory = betting_service_factory
        self._get_user_equipment_use_case = get_user_equipment_use_case
        self._chat_use_case = chat_use_case

    def _build_uow(self, db: Session, read_only: bool) -> RollUnitOfWork:
        return SqlAlchemyRollUnitOfWork(
            session=db,
            economy_policy=self._economy_policy_factory.get(db),
            betting_service=self._betting_service_factory.get(db),
            slot_emoji_repository=SlotEmojiRepositoryImpl(db),
            get_user_equipment_use_case=self._get_user_equipment_use_case,
            chat_use_case=self._chat_use_case,
            read_only=read_only,
        )
