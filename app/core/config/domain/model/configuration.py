from dataclasses import dataclass

from app.core.config.domain.model.application import ApplicationConfig
from app.core.config.domain.model.bot import BotConfig
from app.core.config.domain.model.db import DatabaseConfig
from app.core.config.domain.model.logging import LoggingConfig


@dataclass(frozen=True)
class Config:
    application: ApplicationConfig
    db: DatabaseConfig
    logging: LoggingConfig
    bot: BotConfig
