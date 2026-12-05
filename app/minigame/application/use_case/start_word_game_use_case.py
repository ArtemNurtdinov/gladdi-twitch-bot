import json
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta

from app.ai.gen.conversation.domain.models import AIMessage, Role
from app.ai.gen.llm.domain.exceptions.llm_exceptions import LLMClientError
from app.ai.gen.llm.domain.llm_repository import LLMRepository
from app.ai.gen.llm.domain.openai_settings_repository import OpenAISettingsRepository
from app.ai.gen.prompt.domain.system_prompt_repository import SystemPromptRepository
from app.common.infrastructure.db.session_scoped_factory import SessionScopedFactory
from app.common.infrastructure.db.types import SessionFactory
from app.core.logger.domain.logger import Logger
from app.minigame.application.uow.minigame_uow import MinigameUnitOfWorkFactory
from app.minigame.domain.minigame_repository import MinigameRepository
from app.minigame.domain.model.word_guess import WordGuessGame
from app.platform.command.domain.command_settings_repository import CommandSettingsRepository
from app.platform.command.domain.model.command_settings import CommandSettings


class StartWordGameUseCase:
    WORD_GAME_DURATION_MINUTES = 5
    WORD_GAME_MAX_PRIZE = 3000
    _USED_WORDS_LIMIT = 10
    _CHAT_MESSAGES_LIMIT = 50

    def __init__(
        self,
        minigame_repository: MinigameRepository,
        minigame_uow: MinigameUnitOfWorkFactory,
        db_ro_session: SessionFactory,
        system_prompt_repository_factory: SessionScopedFactory[SystemPromptRepository],
        openai_settings_repository_factory: SessionScopedFactory[OpenAISettingsRepository],
        llm_repository: LLMRepository,
        command_settings_repository_factory: SessionScopedFactory[CommandSettingsRepository],
        send_channel_message: Callable[[str], Awaitable[None]],
        logger: Logger,
    ):
        self._minigame_repository = minigame_repository
        self._minigame_uow = minigame_uow
        self._db_ro_session = db_ro_session
        self._system_prompt_repository_factory = system_prompt_repository_factory
        self._openai_settings_repository_factory = openai_settings_repository_factory
        self._llm_repository = llm_repository
        self._command_settings_repository_factory = command_settings_repository_factory
        self._send_channel_message = send_channel_message
        self._logger = logger.create_child(__name__)

    def _settings(self, channel_name: str) -> CommandSettings:
        with self._db_ro_session() as session:
            stored = self._command_settings_repository_factory.get(session).get_by_channel(channel_name)
        if stored is None:
            return CommandSettings.defaults()
        return stored

    async def start(self, channel_name: str, bot_name: str):
        with self._minigame_uow.create(read_only=True) as uow:
            used_words = uow.get_used_words_use_case.get_used_words(channel_name, limit=self._USED_WORDS_LIMIT)
            last_messages = uow.chat_use_case.get_last_chat_messages(channel_name, limit=self._CHAT_MESSAGES_LIMIT)

        chat_text = "\n".join(f"{m.user_name}: {m.content}" for m in last_messages)
        avoid_clause = "\n\nНе используй ранее загаданные слова: " + ", ".join(used_words) if used_words else ""

        task = (
            "Проанализируй последние сообщения из чата и выбери (или придумай) существительное (ОДНО слово),"
            " связанное по смыслу с обсуждаемыми темами. Придумай короткую подсказку-описание к нему."
            '\nОтвет верни строго в JSON без дополнительного текста: {"word": "слово", "hint": "краткая подсказка"}.'
            "\nТребования: слово только из букв, без пробелов и дефисов; подсказка до 100 символов."
        )
        prompt = task + avoid_clause
        if chat_text:
            prompt += "\n\nВот сообщения чата (ник: текст):\n" + chat_text

        with self._db_ro_session() as session:
            settings = self._openai_settings_repository_factory.get(session).get_by_channel(channel_name)
            if settings is None or not settings.api_key:
                raise LLMClientError("Ключ ChatGPT не задан")
            if not settings.model:
                raise LLMClientError("Модель ChatGPT не задана")
            system_prompt = self._system_prompt_repository_factory.get(session).get_system_prompt(channel_name)
            ai_messages = [AIMessage(role=Role.SYSTEM, content=system_prompt.prompt), AIMessage(role=Role.USER, content=prompt)]
        assistant_response = await self._llm_repository.generate_ai_response(ai_messages, settings)

        assistant_message = assistant_response.message

        with self._minigame_uow.create() as uow:
            uow.conversation_service.save_conversation_to_db(channel_name, task, assistant_message)

        data = json.loads(assistant_message)
        word = str(data.get("word", "")).strip()
        hint = str(data.get("hint", "")).strip()
        final_word = word.strip().lower()

        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(minutes=self.WORD_GAME_DURATION_MINUTES)
        game = WordGuessGame(
            channel_name,
            word,
            hint,
            start_time,
            end_time,
            prize_amount=self.WORD_GAME_MAX_PRIZE,
            is_active=True,
            winner=None,
            winning_time=None,
            guessed_letters=set(),
        )

        self._minigame_repository.save_word_gues_game(channel_name, game)

        with self._minigame_uow.create() as uow:
            uow.add_used_words_use_case.add_used_words(channel_name, final_word)

        masked = game.get_masked_word()
        settings = self._settings(channel_name)
        game_message = (
            f"НОВАЯ ИГРА 'поле чудес'! Слово из {len(game.target_word)} букв. Подсказка: {hint}. "
            f"Слово: {masked}. Приз: до {self.WORD_GAME_MAX_PRIZE} монет. "
            f"Угадывайте буквы: {settings.prefix}{settings.guess_letter} <буква> "
            f"или слово: {settings.prefix}{settings.guess_word} <слово>. "
            f"Время на игру: {self.WORD_GAME_DURATION_MINUTES} минут"
        )

        await self._send_channel_message(game_message)

        with self._minigame_uow.create() as uow:
            uow.chat_use_case.save_chat_message(
                channel_name=channel_name, user_name=bot_name, content=game_message, current_time=datetime.now(UTC)
            )
