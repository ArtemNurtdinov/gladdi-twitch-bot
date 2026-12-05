from collections import Counter
from datetime import UTC, datetime

from app.ai.gen.llm.application.usecase.generate_response_use_case import GenerateResponseUseCase
from app.ai.gen.prompt.prompt_service import PromptService
from app.chat.application.model.chat_summary_state import ChatSummaryState
from app.common.infrastructure.db.session_scoped_factory import SessionScopedFactory
from app.common.infrastructure.db.types import SessionFactory
from app.core.logger.domain.logger import Logger
from app.economy.domain.models import TransactionType
from app.minigame.domain.minigame_repository import MinigameRepository
from app.notification.domain.client_factory import NotificationClientFactory
from app.notification.domain.model.telegram_settings import TelegramSettings
from app.notification.domain.telegram_settings_repository import TelegramSettingsRepository
from app.platform.domain.repository import PlatformRepository
from app.stream.application.uow.stream_status_uow import StreamStatusUnitOfWorkFactory
from app.stream.domain.model.info import StreamInfo
from app.stream.domain.model.stat import StreamStatistics
from app.viewer.application.port.viewer_cache_port import ViewerCachePort


class HandleStreamStatusUseCase:
    def __init__(
        self,
        user_cache: ViewerCachePort,
        platform_repository: PlatformRepository,
        stream_status_uow: StreamStatusUnitOfWorkFactory,
        minigame_repository: MinigameRepository,
        telegram_settings_repository_factory: SessionScopedFactory[TelegramSettingsRepository],
        notification_client_factory: NotificationClientFactory,
        generate_response_use_case_factory: SessionScopedFactory[GenerateResponseUseCase],
        state: ChatSummaryState,
        session_ro_factory: SessionFactory,
        prompt_service: PromptService,
        logger: Logger,
    ):
        self._user_cache = user_cache
        self._platform_repository = platform_repository
        self._stream_status_uow = stream_status_uow
        self._minigame_repository = minigame_repository
        self._telegram_settings_repository_factory = telegram_settings_repository_factory
        self._notification_client_factory = notification_client_factory
        self._generate_response_use_case_factory = generate_response_use_case_factory
        self._state = state
        self._session_ro = session_ro_factory
        self._prompt_service = prompt_service
        self._logger = logger.create_child(__name__)

    async def handle(self, channel_name: str):
        broadcaster_id = await self._user_cache.get_viewer_id(channel_name)

        if not broadcaster_id:
            self._logger.log_error(f"Не удалось получить ID канала {channel_name}. Пропускаем проверку.")
            return

        stream_status = await self._platform_repository.get_stream_status(broadcaster_id)

        if stream_status is None:
            self._logger.log_error(f"Не удалось получить статус стрима для канала {channel_name}")
            return

        game_name = stream_status.stream_data.game_name if stream_status.is_online and stream_status.stream_data else None
        title = stream_status.stream_data.title if stream_status.is_online and stream_status.stream_data else None

        with self._stream_status_uow.create(read_only=True) as uow:
            active_stream = uow.stream_repository.get_active_stream(channel_name)

        if stream_status.is_online and active_stream is None:
            self._logger.log_info(f"Стрим начался: {game_name} - {title}")
            await self._handle_stream_start(channel_name, game_name, title)

        elif not stream_status.is_online and active_stream is not None:
            await self._handle_stream_end(channel_name=channel_name, active_stream=active_stream)

        elif stream_status.is_online and active_stream:
            if active_stream.game_name != game_name or active_stream.title != title:
                with self._stream_status_uow.create() as uow:
                    uow.stream_repository.update_stream_metadata(active_stream.id, game_name, title)
                self._logger.log_info(f"Обновлены метаданные стрима: игра='{game_name}', название='{title}'")

    async def _handle_stream_start(self, channel_name: str, game_name: str | None, title: str | None):
        started_at = datetime.now(UTC)
        try:
            with self._stream_status_uow.create() as uow:
                uow.stream_repository.start_new_stream(channel_name, started_at, game_name, title)
            self._minigame_repository.set_stream_start_time(channel_name, started_at)
            self._logger.log_info(f"handle stream start for {channel_name}: {started_at}")
            await self._stream_announcement(channel_name, game_name, title)
            self._state.current_stream_summaries = []
            self._state.last_chat_summary_time = started_at
        except Exception as e:
            self._logger.log_exception("Ошибка при создании стрима:", e)

    async def _handle_stream_end(self, channel_name: str, active_stream: StreamInfo):
        finish_time = datetime.now(UTC)
        self._logger.log_info("Стрим завершён")
        with self._stream_status_uow.create() as uow:
            uow.stream_repository.end_stream(active_stream.id, finish_time)

            active_sessions = uow.viewer_repository.get_active_sessions(active_stream.id)

            for session in active_sessions:
                session_duration = finish_time - session.session_start
                session_minutes = int(session_duration.total_seconds() / 60)
                total_minutes = session.total_minutes + session_minutes
                uow.viewer_repository.finish_session(active_stream.id, session.channel_name, session.user_name, total_minutes, finish_time)

            total_viewers = uow.viewer_repository.get_unique_viewers_count(active_stream.id)
            uow.stream_repository.update_stream_total_viewers(active_stream.id, total_viewers)
            self._logger.log_info(f"Стрим завершен в БД: ID {active_stream.id}")

        self._minigame_repository.reset_stream_state(channel_name)

        with self._stream_status_uow.create(read_only=True) as uow:
            battles = uow.battle_use_case.get_battles(channel_name, active_stream.started_at)

        with self._stream_status_uow.create(read_only=True) as uow:
            chat_messages = uow.chat_use_case.get_chat_messages(
                channel_name=channel_name,
                from_time=active_stream.started_at,
                to_time=finish_time,
            )

        stats = self._build_stream_statistics(chat_messages, battles)

        try:
            await self._stream_summarize(
                stream_stat=stats,
                channel_name=channel_name,
                stream_start_dt=active_stream.started_at,
                stream_end_dt=finish_time,
            )
        except Exception as e:
            self._logger.log_exception("Ошибка при вызове stream_summarize:", e)

    @staticmethod
    def _build_stream_statistics(chat_messages, battles) -> StreamStatistics:
        total_messages = len(chat_messages)
        unique_users = len(set(msg.user_name for msg in chat_messages))
        user_counts = Counter(msg.user_name for msg in chat_messages)
        top_user = user_counts.most_common(1)[0][0] if user_counts else None

        total_battles = len(battles)
        winner_counts = Counter(b.winner for b in battles)
        top_winner = winner_counts.most_common(1)[0][0] if battles else None

        return StreamStatistics(total_messages, unique_users, top_user, total_battles, top_winner)

    async def _stream_announcement(self, channel_name: str, game_name: str | None, title: str | None):
        settings = self._load_telegram_settings(channel_name)
        if settings is None or not settings.bot_token or settings.group_id is None:
            return
        prompt = (
            f"Объяви начало стрима!"
            f"\nНазвание: {title}"
            f"\nКатегория: {game_name}"
            f"\nАнонс должен быть кратким и забавным."
            f"\nУкажи ссылку на канал: https://twitch.tv/{channel_name}"
        )
        with self._session_ro() as session:
            result = await self._generate_response_use_case_factory.get(session).generate_response(
                prompt, channel_name, include_history=False
            )
        try:
            await self._notify(result, channel_name, settings)
        except Exception as e:
            self._logger.log_exception("Ошибка отправки анонса в Telegram:", e)

    async def _stream_summarize(self, stream_stat: StreamStatistics, channel_name: str, stream_start_dt, stream_end_dt):
        self._logger.log_info("Создание итогового отчёта о стриме")

        if self._state.last_chat_summary_time is None:
            self._state.last_chat_summary_time = stream_start_dt

        with self._stream_status_uow.create(read_only=True) as uow:
            last_messages = uow.chat_use_case.get_chat_messages(
                channel_name=channel_name,
                from_time=self._state.last_chat_summary_time,
                to_time=stream_end_dt,
            )

        if last_messages:
            chat_text = "\n".join(f"{m.user_name}: {m.content}" for m in last_messages)
            prompt = self._prompt_service.get_stream_chat_summarize(chat_text)
            with self._session_ro() as session:
                result = await self._generate_response_use_case_factory.get(session).generate_response(
                    prompt, channel_name, include_history=False
                )
            self._state.current_stream_summaries.append(result)

        duration = stream_end_dt - stream_start_dt
        hours, remainder = divmod(int(duration.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        duration_str = f"{hours:02}:{minutes:02}:{seconds:02}"
        top_user = stream_stat.top_user if stream_stat.top_user else "нет"

        stream_stat_message = f"Длительность: {duration_str}. Сообщений: {stream_stat.total_messages}. Самый активный: {top_user}."

        if stream_stat.total_battles > 0:
            stream_stat_message += f" Битв за стрим: {stream_stat.total_battles}. Главный победитель: {stream_stat.top_winner}."

        if stream_stat.top_user and stream_stat.top_user != "нет":
            reward_amount = 200
            with self._stream_status_uow.create() as uow:
                uow.economy_policy.add_balance(
                    channel_name=channel_name,
                    user_name=stream_stat.top_user,
                    amount=reward_amount,
                    transaction_type=TransactionType.SPECIAL_EVENT,
                    description="Награда за самую высокую активность в стриме",
                )
                stream_stat_message += f" {stream_stat.top_user} получает награду {reward_amount} монет за активность!"

        self._logger.log_info(f"Статистика стрима: {stream_stat_message}")

        prompt = f"Трансляция завершена.\n{stream_stat_message}"

        if self._state.current_stream_summaries:
            summary_text = "\n".join(self._state.current_stream_summaries)
            self._logger.log_info(f"Суммаризация чата: {summary_text}")
            prompt += f"\n\nВыжимка из того, что происходило на стриме: {summary_text}"

        prompt += "\n\nНа основе предоставленной информации подведи небольшой итог трансляции (с юмором)."
        with self._session_ro() as session:
            result = await self._generate_response_use_case_factory.get(session).generate_response(
                prompt, channel_name, include_history=False
            )

        self._logger.log_info(f"Итоговый промпт для подведения итогов стрима: {prompt}")

        with self._stream_status_uow.create() as uow:
            uow.conversation_service.save_conversation_to_db(channel_name, prompt, result)

        self._state.current_stream_summaries = []
        self._state.last_chat_summary_time = None

        try:
            await self._notify(result, channel_name)
        except Exception as e:
            self._logger.log_exception("Ошибка отправки итога стрима в Telegram:", e)

    def _load_telegram_settings(self, channel_name: str) -> TelegramSettings | None:
        with self._session_ro() as session:
            return self._telegram_settings_repository_factory.get(session).get_by_channel(channel_name)

    async def _notify(self, text: str, channel_name: str, settings: TelegramSettings | None = None) -> None:
        if settings is None:
            settings = self._load_telegram_settings(channel_name)
        if settings is None or not settings.bot_token or settings.group_id is None:
            return
        repository = self._notification_client_factory.create(settings.bot_token, settings.proxy_url)
        await repository.send_notification(chat_id=settings.group_id, text=text)
