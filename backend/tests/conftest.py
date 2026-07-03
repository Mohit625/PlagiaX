import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["PLAGIAX_DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"

import pytest
from fastapi.testclient import TestClient

from app.api.main import app
from app.database.db import init_db


@pytest.fixture(scope="session", autouse=True)
def _init_test_db():
    init_db()


@pytest.fixture
def client():
    return TestClient(app)
