from logging.config import fileConfig
from alembic import context

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine, event
from database import Base

from models.product import Product
from models.category import Category
from models.tag import Tag
from models.user import User
from models.product_tag import ProductTag

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

DATABASE_URL = config.get_main_option("sqlalchemy.url")

migration_engine = create_engine(DATABASE_URL)


@event.listens_for(migration_engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    with migration_engine.connect() as connection:
        dbapi_connection = connection.connection.driver_connection

        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=OFF")
        cursor.close()

        try:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
            )

            with context.begin_transaction():
                context.run_migrations()

        finally:
            if connection.in_transaction():
                connection.rollback()

            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

            foreign_keys = dbapi_connection.execute("PRAGMA foreign_keys").fetchone()[0]

            print(f"Foreign keys enabled: {foreign_keys}")


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
