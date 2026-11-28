import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.ai.gen.llm.presentation import openai_key_routes
from app.ai.gen.prompt.presentation import system_prompt_routes
from app.auth.presentation import auth_routes
from app.betting.presentation import slot_emoji_routes
from app.bootstrap.app_container import AppContainer
from app.bot.presentation.api import bot_routes, bot_twitch_routes
from app.chat.presentation import chat_routes
from app.common.infrastructure.db.db import init_db
from app.follow.presentation import followers_routes
from app.joke.presentation.api import joke_routes
from app.notification.presentation import telegram_settings_routes
from app.periodic_message.presentation.api import periodic_message_routes
from app.platform.auth.presentation import twitch_credentials_routes
from app.platform.command.presentation import command_settings_routes
from app.shop.presentation.api import shop_routes
from app.stream.presentation import stream_routes
from app.viewer.presentation.api import viewer_routes


class Application:
    _APPLICATION_NAME = "GLaDDi Bot"
    _APPLICATION_DESCRIPTION = "API для управления GLaDDi"
    _VERSION = "1.0.0"
    _DOCS_URL = "/docs"

    def __init__(self, app_container: AppContainer):
        self.app_container = app_container
        self.fast_api = FastAPI(
            title=self._APPLICATION_NAME,
            description=self._APPLICATION_DESCRIPTION,
            version=self._VERSION,
            docs_url=self._DOCS_URL,
        )

        self._setup_middleware()
        self._setup_routes()
        self._setup_health_checks()
        self.fast_api.state.app = app_container

    def _setup_middleware(self):
        self.fast_api.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    def _setup_routes(self):
        self.fast_api.include_router(auth_routes.router, prefix="/api/v1/auth", tags=["Authentication"])
        self.fast_api.include_router(auth_routes.admin_router, prefix="/api/v1/admin", tags=["Administration"])
        self.fast_api.include_router(system_prompt_routes.admin_router, prefix="/api/v1/ai", tags=["System Prompt"])
        self.fast_api.include_router(openai_key_routes.admin_router, prefix="/api/v1/ai", tags=["OpenAI"])
        self.fast_api.include_router(chat_routes.router, prefix="/api/v1/messages", tags=["Chat"])
        self.fast_api.include_router(bot_routes.router, prefix="/api/v1/bot", tags=["Bot Manager"])
        self.fast_api.include_router(bot_twitch_routes.router, prefix="/api/v1/bot", tags=["Twitch Bot"])
        self.fast_api.include_router(twitch_credentials_routes.admin_router, prefix="/api/v1/bot", tags=["Twitch"])
        self.fast_api.include_router(telegram_settings_routes.admin_router, prefix="/api/v1/telegram", tags=["Telegram"])
        self.fast_api.include_router(joke_routes.router, prefix="/api/v1/jokes", tags=["Jokes"])
        self.fast_api.include_router(periodic_message_routes.router, prefix="/api/v1/periodic-messages", tags=["Periodic Messages"])
        self.fast_api.include_router(stream_routes.router, prefix="/api/v1/streams", tags=["Streams"])
        self.fast_api.include_router(followers_routes.router, prefix="/api/v1/followers", tags=["Followers"])
        self.fast_api.include_router(viewer_routes.router, prefix="/api/v1", tags=["Users"])
        self.fast_api.include_router(shop_routes.router, prefix="/api/v1/shop", tags=["Shop"])
        self.fast_api.include_router(slot_emoji_routes.admin_router, prefix="/api/v1", tags=["Slot"])
        self.fast_api.include_router(command_settings_routes.admin_router, prefix="/api/v1", tags=["Commands"])

    def _setup_health_checks(self):
        @self.fast_api.get("/", tags=["Health"])
        async def root():
            return {"message": "GLaDDi Twitch Bot API", "version": "1.0.0", "docs": "/docs"}

        @self.fast_api.get("/health", tags=["Health"])
        async def health_check():
            return {"status": "healthy", "message": "API is running", "service": "GLaDDi Twitch Bot"}

    def run(self):
        config = self.app_container.config
        logger = self.app_container.logger

        host = config.application.host
        port = config.application.port

        init_db(config.db)

        logger.log_info(f"Запуск на http://{host}:{port}")

        uvicorn.run(app=self.fast_api, host=host, port=port, log_level="info")


if __name__ == "__main__":
    Application(AppContainer.create()).run()
