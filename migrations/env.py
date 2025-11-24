import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context

# ----------------------------------
# Add project root to PYTHONPATH
# ----------------------------------
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# ----------------------------------
# Alembic Config
# ----------------------------------
config = context.config

# Logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ----------------------------------
# Import Base + DATABASE_URL
# ----------------------------------
from app.core.db import Base, DATABASE_URL

# Alembic target metadata
target_metadata = Base.metadata

# Set DB URL dynamically
config.set_main_option("sqlalchemy.url", DATABASE_URL)


# ----------------------------------
# Offline Migrations (not used usually)
# ----------------------------------
def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


# ----------------------------------
# Online Migrations
# ----------------------------------
def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True
        )

        with context.begin_transaction():
            context.run_migrations()


# ----------------------------------
# Run env
# ----------------------------------
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
