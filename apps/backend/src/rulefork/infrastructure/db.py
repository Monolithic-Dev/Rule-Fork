"""PostgreSQL 18 SQLAlchemy 2.x engine and principal-scoped transaction helper."""

from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker


def create_db_engine(dsn: str | None = None) -> Engine:
    url = dsn or os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not configured")
    return create_engine(
        url,
        pool_size=5,
        max_overflow=0,
        pool_pre_ping=True,
    )


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)


@contextmanager
def scoped_session(
    session_factory: sessionmaker[Session],
    principal_id: UUID,
) -> Iterator[Session]:
    """Open a transaction with `rulefork.principal_id` bound locally."""
    with session_factory.begin() as session:
        session.execute(
            text("SELECT set_config('rulefork.principal_id', :id, true)"),
            {"id": str(principal_id)},
        )
        yield session
