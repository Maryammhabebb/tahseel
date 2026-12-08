from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import get_settings
from app.db import get_session
from app.main import app

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def test_engine():
    engine = create_engine(get_settings().test_database_url)
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def migrated_engine(test_engine):
    """tahseel_test upgraded to the latest migration, once per test run.

    Tests use the real migrations, never Base.metadata.create_all, so a missing
    or wrong migration fails here instead of in production.
    """
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", get_settings().test_database_url.replace("%", "%%"))
    command.upgrade(cfg, "head")
    return test_engine


@pytest.fixture
def db_session(migrated_engine):
    """A session inside a transaction that is rolled back after the test.

    join_transaction_mode="create_savepoint" means session.commit() or
    session.rollback() inside a test only touch a SAVEPOINT, so the outer
    transaction can still undo everything and tests never see each other's rows.
    """
    connection = migrated_engine.connect()
    outer = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        outer.rollback()
        connection.close()


@pytest.fixture
def client(test_engine):
    """TestClient whose DB sessions are bound to the test database, never the dev one."""
    TestSession = sessionmaker(bind=test_engine)

    def override_get_session():
        with TestSession() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    yield TestClient(app)
    app.dependency_overrides.clear()
