from sqlalchemy import inspect, text

from app.betting.infrastructure.db.slot_emoji import SlotEmojiRow
from app.common.infrastructure.db.db import get_engine, init_db
from app.core.di.application_container import ApplicationContainer


def create_slot_emoji_table() -> None:
    engine = get_engine()
    inspector = inspect(engine)
    if inspector.has_table(SlotEmojiRow.__tablename__):
        columns = {column["name"] for column in inspector.get_columns(SlotEmojiRow.__tablename__)}
        if "channel_name" in columns:
            print("Таблица slot_emoji уже привязана к каналу")
            return
        with engine.begin() as connection:
            row_count = connection.execute(text("SELECT COUNT(*) FROM slot_emoji")).scalar()
        if row_count:
            raise SystemExit("В slot_emoji уже есть строки без канала. Очисти таблицу и запусти скрипт снова.")
        with engine.begin() as connection:
            SlotEmojiRow.__table__.drop(bind=connection)

    with engine.begin() as connection:
        SlotEmojiRow.__table__.create(bind=connection)
    print("Таблица slot_emoji создана")


if __name__ == "__main__":
    app_container = ApplicationContainer()
    init_db(app_container.config.db)
    create_slot_emoji_table()
