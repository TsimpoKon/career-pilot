import os
import tempfile
from pathlib import Path
import pytest

_temp = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(_temp.name) / "tests.db")
os.environ["APP_SECRET"] = "test-only-secret-not-for-production-123"

from app.db import Base, engine
from app import models
from app.rate_limit import _attempts

@pytest.fixture(autouse=True)
def isolated_database():
    _attempts.clear()
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)

def pytest_sessionfinish(session, exitstatus):
    engine.dispose()
    _temp.cleanup()
