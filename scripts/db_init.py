from sqlalchemy import text

from app.ai.gen.conversation.infrastructure.db.ai_message import AIMessage
from app.ai.gen.llm.infrastructure.db.openai_settings import OpenAISettingsRow
from app.ai.gen.prompt.infrastructure.db.system_prompt import SystemPromptRow
from app.auth.application.dto import UserCreateDto, UserRole
from app.auth.application.mapper.user_mapper import UserMapper
from app.auth.application.usecase.create_user_from_admin_use_case import CreateUserFromAdminUseCase
from app.auth.application.usecase.get_user_by_email_use_case import GetUserByEmailUseCase
from app.auth.infrastructure.auth_repository import AuthRepositoryImpl
from app.auth.infrastructure.db.access_token import AccessToken
from app.auth.infrastructure.db.user import User
from app.auth.infrastructure.password_hasher import BcryptPasswordHasher
from app.battle.infrastructure.db.battle_history import BattleHistory
from app.betting.infrastructure.db.bet_history import BetHistory
from app.betting.infrastructure.db.slot_emoji import SlotEmojiRow
from app.chat.infrastructure.db.chat_message import ChatMessage
from app.common.infrastructure.db.db import db_ro_session, db_rw_session, get_engine, init_db
from app.core.di.application_container import ApplicationContainer
from app.economy.infrastructure.db.transaction_history import TransactionHistory
from app.economy.infrastructure.db.user_balance import UserBalance
from app.equipment.infrastructure.db.user_equipment import UserEquipment
from app.follow.infrastructure.db.follower import ChannelFollowerRow
from app.joke.infrastructure.db.configuration import JokesConfigurationRow
from app.minigame.infrastructure.db.word_history import WordHistory
from app.notification.infrastructure.db.telegram_settings import TelegramSettingsRow
from app.periodic_message.infrastructure.db.periodic_message import PeriodicMessageRow
from app.platform.auth.infrastructure.db.twitch_credentials import TwitchCredentialsRow
from app.platform.command.infrastructure.db.command_settings import CommandSettingsRow
from app.shop.infrastructure.db.model.shop_item import ShopItem
from app.stream.infrastructure.db.stream import Stream
from app.viewer.session.infrastructure.db.model.viewer_session import StreamViewerSession


def test_connection():
    try:
        with get_engine().connect() as connection:
            result = connection.execute(text("SELECT version();"))
            version = result.scalar()
            print(f"Подключение успешно! Версия PostgreSQL: {version}")

            tables_result = connection.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';"))
            tables = [row[0] for row in tables_result]

            if tables:
                print(f"Найденные таблицы в базе данных: {', '.join(tables)}")
            else:
                print("В базе данных нет таблиц.")

    except Exception as e:
        print(f"Ошибка подключения к базе данных: {e}")


def create_tables():
    try:
        with get_engine().begin() as connection:
            AIMessage.__table__.create(bind=connection, checkfirst=True)
            ChatMessage.__table__.create(bind=connection, checkfirst=True)
            BattleHistory.__table__.create(bind=connection, checkfirst=True)
            BetHistory.__table__.create(bind=connection, checkfirst=True)
            SlotEmojiRow.__table__.create(bind=connection, checkfirst=True)
            CommandSettingsRow.__table__.create(bind=connection, checkfirst=True)
            UserBalance.__table__.create(bind=connection, checkfirst=True)
            TransactionHistory.__table__.create(bind=connection, checkfirst=True)
            UserEquipment.__table__.create(bind=connection, checkfirst=True)
            Stream.__table__.create(bind=connection, checkfirst=True)
            StreamViewerSession.__table__.create(bind=connection, checkfirst=True)
            WordHistory.__table__.create(bind=connection, checkfirst=True)
            User.__table__.create(bind=connection, checkfirst=True)
            AccessToken.__table__.create(bind=connection, checkfirst=True)
            ChannelFollowerRow.__table__.create(bind=connection, checkfirst=True)
            SystemPromptRow.__table__.create(bind=connection, checkfirst=True)
            OpenAISettingsRow.__table__.create(bind=connection, checkfirst=True)
            TwitchCredentialsRow.__table__.create(bind=connection, checkfirst=True)
            ShopItem.__table__.create(bind=connection, checkfirst=True)
            JokesConfigurationRow.__table__.create(bind=connection, checkfirst=True)
            PeriodicMessageRow.__table__.create(bind=connection, checkfirst=True)
            TelegramSettingsRow.__table__.create(bind=connection, checkfirst=True)
        print("Таблицы успешно созданы!")

        with get_engine().connect() as connection:
            tables_result = connection.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';"))
            tables = [row[0] for row in tables_result]
            print(f"Таблицы после создания: {', '.join(tables)}")

    except Exception as e:
        print(f"Ошибка при создании таблиц: {e}")


def create_admin():
    try:
        password_hasher = BcryptPasswordHasher()
        with db_ro_session() as db:
            get_user_by_email_use_case = GetUserByEmailUseCase(auth_repository=AuthRepositoryImpl(db), user_mapper=UserMapper())
            existing_user = get_user_by_email_use_case.get_user_by_email("artem.nefrit@gmail.com")
            if existing_user:
                print("   Пользователь с email 'artem.nefrit@gmail.com' уже существует!")
                return

        user_data = UserCreateDto(
            email="artem.nefrit@gmail.com", first_name="Артем", last_name="Нуртдинов", password="12345", role=UserRole.ADMIN, is_active=True
        )

        with db_rw_session() as db:
            create_user_use_case = CreateUserFromAdminUseCase(
                password_hasher=password_hasher,
                auth_repo=AuthRepositoryImpl(db),
                user_mapper=UserMapper(),
            )
            user = create_user_use_case.create_user(user_data)
            print("    Администратор успешно создан!")
            print(f"   ID: {user.id}")
            print(f"   Email: {user.email}")
            print(f"   Имя: {user.first_name} {user.last_name}")
            print(f"   Роль: {user.role.value}")
            print(f"   Активен: {user.is_active}")
            print(f"   Создан: {user.created_at}")

    except Exception as e:
        print(f"Ошибка создания администратора: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    app_container = ApplicationContainer()
    init_db(app_container.config.db)
    test_connection()
    create_tables()
    create_admin()
