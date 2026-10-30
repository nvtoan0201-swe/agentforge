"""Alembic environment: one shared migration history for every module (data-model.md, Section 4)."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.modules.accounts import models as accounts_models  # noqa: F401
from app.modules.admin import models as admin_models  # noqa: F401
from app.modules.agents import models as agents_models  # noqa: F401
from app.modules.delivery import models as delivery_models  # noqa: F401
from app.modules.proposals import models as proposals_models  # noqa: F401
from app.modules.requests import models as requests_models  # noqa: F401
from app.modules.testchat import models as testchat_models  # noqa: F401
from app.modules.wallet import models as wallet_models  # noqa: F401
from app.shared.config import get_settings
from app.shared.db import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

config.set_main_option("sqlalchemy.url", get_settings().database_url)
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
