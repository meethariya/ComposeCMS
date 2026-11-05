from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context
from app.core import settings

config = context.config
database_urls = {
    "neondb": settings.database_url,
    "edge": settings.edge_database_url,
}
database_name = config.config_ini_section
if database_name == "alembic":
    database_name = "neondb"

database_url = database_urls.get(database_name)
if database_url is None:
    raise ValueError(f"Unsupported Alembic database section: {database_name}")
config.set_main_option("sqlalchemy.url", str(database_url))

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


if database_name == "neondb":
    from app.db import models

    target_metadata = models.Base.metadata
else:
    from app.db import edge_models

    target_metadata = edge_models.EdgeBase.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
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
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata, compare_server_default=True
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
