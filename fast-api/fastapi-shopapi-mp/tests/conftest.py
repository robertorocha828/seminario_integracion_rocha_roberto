# tests/conftest.py
import pytest
from fastapi.testclient import TestClient

from app.presentation.main_mp import app


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)